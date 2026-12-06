import Foundation
import Darwin
import FamilyControls
import ManagedSettings
import DeviceActivity

@available(iOS 16.0, *)
struct StudyFocusLease: Codable, Equatable {
    let activity: String
    let deadline: Date
}

@available(iOS 16.0, *)
struct StudyFocusModel: Codable, Equatable {
    var owner: String? = nil
    var enabled = false
    // Expand categories into the specific applications chosen in Apple's picker.
    var selection = FamilyActivitySelection(includeEntireCategory: true)
    var lease: StudyFocusLease? = nil
}

/// focus.json in the App Group is the record of what is shielded: the app and
/// the monitor extension share it under one short file lock. The lock covers
/// reading and writing the file only. The app never holds it while it asks
/// Screen Time for anything (those requests can wait on system services, and
/// startMonitoring can wake the extension, which then needs the lock).
///
/// Order that keeps a shield releasable:
/// - a shield goes on only after its monitoring is registered and its lease
///   is written, so a process kill still leaves a lease the extension releases;
/// - a lease is removed from the file only after its shield is lifted, so a
///   kill never leaves a shield that no stored lease accounts for.
@available(iOS 16.0, *)
enum StudyFocusStore {
    static let group = "group.com.nextstepuni.app.studyfocus"
    static let settings = ManagedSettingsStore(named: ManagedSettingsStore.Name("nextstepuni.study"))
    static let center = DeviceActivityCenter()
    /// Looked up once per process: the container does not move.
    private static let container = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: group)
    static var available: Bool { container != nil }

    enum Failure: Error { case unavailable, locked, wrongOwner, noSelection, unauthorized }

    /// Bounded waits for the lock. Each side holds it for a file read or write
    /// (the extension also for one clear), so a long wait means something is
    /// wrong: the app gives up off the main thread, and the extension gives up
    /// and leaves the state for the app to reconcile.
    private static let appWait: TimeInterval = 3
    private static let extensionWait: TimeInterval = 5
    private static let retryPause: useconds_t = 20_000

    // MARK: The file and its lock

    private static func locked<T>(waitingUpTo limit: TimeInterval, _ body: (URL) throws -> T) throws -> T {
        guard let directory = container else { throw Failure.unavailable }
        let lock = open(directory.appendingPathComponent("focus.lock").path, O_CREAT | O_RDWR, S_IRUSR | S_IWUSR)
        guard lock >= 0 else { throw Failure.locked }
        defer { close(lock) }
        var attempts = Int(limit * 1_000_000 / Double(retryPause))
        while flock(lock, LOCK_EX | LOCK_NB) != 0 {
            guard errno == EWOULDBLOCK || errno == EINTR, attempts > 0 else { throw Failure.locked }
            attempts -= 1
            usleep(retryPause)
        }
        defer { flock(lock, LOCK_UN) }
        return try body(directory)
    }

    private static func fileURL(in directory: URL) -> URL { directory.appendingPathComponent("focus.json") }

    /// nil when focus.json exists but cannot be read: it may hide a lease.
    private static func load(_ directory: URL) -> StudyFocusModel? {
        let file = fileURL(in: directory)
        guard FileManager.default.fileExists(atPath: file.path) else { return StudyFocusModel() }
        return try? JSONDecoder().decode(StudyFocusModel.self, from: Data(contentsOf: file))
    }

    private static func persist(_ model: StudyFocusModel, in directory: URL) throws {
        var file = fileURL(in: directory)
        try JSONEncoder().encode(model).write(to: file, options: [.atomic, .completeFileProtectionUntilFirstUserAuthentication])
        var values = URLResourceValues()
        values.isExcludedFromBackup = true
        try file.setResourceValues(values)
    }

    /// Changes the stored model under the lock and writes it only if it changed.
    /// `change` must not call Screen Time.
    @discardableResult
    private static func update(_ change: (inout StudyFocusModel) -> Void) throws -> StudyFocusModel {
        try locked(waitingUpTo: appWait) { directory in
            var model = load(directory) ?? StudyFocusModel()
            let before = model
            change(&model)
            if model != before { try persist(model, in: directory) }
            return model
        }
    }

    // MARK: Screen Time requests (never made while the app holds the lock)

    static func stopOwnedMonitoring() {
        let names = center.activities.filter { $0.rawValue.hasPrefix(StudyFocusPolicy.activityPrefix) }
        if !names.isEmpty { center.stopMonitoring(names) }
    }

    /// Lifts what one lease put in place.
    private static func lift(_ lease: StudyFocusLease) {
        settings.clearAllSettings()
        center.stopMonitoring([DeviceActivityName(lease.activity)])
    }

    /// Lifts everything this app may have put in place. Needs no lock: the
    /// extension only ever lifts, and the app's own requests run one at a time.
    private static func liftAll() {
        settings.clearAllSettings()
        stopOwnedMonitoring()
    }

    /// Runs a request that wants nothing shielded; if it fails (for example the
    /// lock stays busy), everything is lifted anyway before the error is passed on.
    private static func liftingOnFailure<T>(_ wantsNothing: Bool, _ body: () throws -> T) throws -> T {
        do { return try body() } catch {
            if wantsNothing { liftAll() }
            throw error
        }
    }

    /// The shield and its monitoring are really in place, not only on record:
    /// a lifted shield whose lease removal failed, or one the system dropped,
    /// must be re-applied rather than reported as active.
    private static func inPlace(_ lease: StudyFocusLease) -> Bool {
        (settings.shield.applications != nil || settings.shield.webDomains != nil)
            && center.activities.contains(DeviceActivityName(lease.activity))
    }

    private static func shield(_ selection: FamilyActivitySelection) {
        settings.shield.applications = selection.applicationTokens.isEmpty ? nil : selection.applicationTokens
        settings.shield.webDomains = selection.webDomainTokens.isEmpty ? nil : selection.webDomainTokens
        // Never shield an entire category, which could also include study tools.
        settings.shield.applicationCategories = nil
        settings.shield.webDomainCategories = nil
    }

    private static func schedule(until end: Date) -> DeviceActivitySchedule {
        let window = StudyFocusPolicy.monitoringWindow(deadline: end, now: Date())
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = TimeZone(secondsFromGMT: 0)!
        let units: Set<Calendar.Component> = [.year, .month, .day, .hour, .minute, .second]
        var start = calendar.dateComponents(units, from: window.start)
        var finish = calendar.dateComponents(units, from: window.end)
        start.calendar = calendar; start.timeZone = calendar.timeZone
        finish.calendar = calendar; finish.timeZone = calendar.timeZone
        return DeviceActivitySchedule(intervalStart: start, intervalEnd: finish, repeats: false)
    }

    // MARK: App side: called only on StudyFocusPlugin's serial queue, never on the main thread

    static func selectionCount(_ model: StudyFocusModel) -> Int {
        model.selection.applicationTokens.count + model.selection.webDomainTokens.count
    }

    static func status(_ model: StudyFocusModel, authorized: Bool) -> [String: Any] {
        ["available": available, "authorized": authorized,
         "enabled": model.enabled, "active": model.lease != nil, "selectionCount": selectionCount(model)]
    }

    /// The stored model, read without writing. An unreadable file may hide a
    /// lease, so everything is lifted before it is replaced with an empty one.
    static func current() throws -> StudyFocusModel {
        if let model = try locked(waitingUpTo: appWait, load) { return model }
        liftAll()
        return try locked(waitingUpTo: appWait) { directory in
            if let model = load(directory) { return model }
            let fresh = StudyFocusModel()
            try persist(fresh, in: directory)
            return fresh
        }
    }

    /// Applies `change` to the stored model. Nothing changed: no write and no
    /// Screen Time request. A lease the change removes is lifted first.
    private static func apply(_ change: (inout StudyFocusModel) -> Void, to stored: StudyFocusModel) throws -> StudyFocusModel {
        var target = stored
        change(&target)
        if target == stored { return stored }
        if let lease = stored.lease, target.lease != lease { lift(lease) }
        return try update(change)
    }

    /// On becoming active, on a permission change and at the deadline.
    /// Returns the deadline still standing, for the plugin's expiry timer.
    static func reconcile(authorized: Bool, atLaunch: Bool) throws -> Date? {
        let stored = try current()
        // Once per launch, a shield with no lease on record is cleared, as every
        // reconcile used to do; after that the record alone decides.
        if atLaunch, stored.lease == nil, selectionCount(stored) > 0 { settings.clearAllSettings() }
        let now = Date()
        let model = try apply({ model in
            if !authorized {
                model.lease = nil
                model.enabled = false
                if selectionCount(model) > 0 { model.selection = FamilyActivitySelection(includeEntireCategory: true) }
            } else if !model.enabled || model.lease.map({ $0.deadline <= now }) == true {
                model.lease = nil
            }
        }, to: stored)
        return model.lease?.deadline
    }

    /// Starts, keeps, moves or lifts the session's shield. Returns the status
    /// and the deadline still standing.
    static func sync(owner: String?, deadline: Date?, authorized: Bool) throws -> (status: [String: Any], deadline: Date?) {
        // Sign-out, pause, end: nothing may stay shielded even if the file is busy.
        let wantsNothing = owner == nil || StudyFocusPolicy.validDeadline(deadline, now: Date()) == nil
        let stored = try liftingOnFailure(wantsNothing) { try current() }
        func settle(_ model: inout StudyFocusModel) {
            if model.owner != owner {
                model = StudyFocusModel()
                model.owner = owner
            }
            if !authorized {
                model.enabled = false
                if selectionCount(model) > 0 { model.selection = FamilyActivitySelection(includeEntireCategory: true) }
            }
        }
        var settled = stored
        settle(&settled)
        let end = owner != nil && settled.enabled && selectionCount(settled) > 0
            ? StudyFocusPolicy.validDeadline(deadline, now: Date()) : nil
        guard let end else {
            // No session to block. With nothing on record this asks nothing of Screen Time.
            let model = try liftingOnFailure(true) { try apply({ settle(&$0); $0.lease = nil }, to: stored) }
            return (status(model, authorized: authorized), nil)
        }
        // This session is already shielded and monitored (pause, resume and a
        // return to the app each send a new deadline; a repeat sends the same).
        if let lease = stored.lease, abs(lease.deadline.timeIntervalSince(end)) < 0.001, inPlace(lease) {
            return (status(stored, authorized: authorized), lease.deadline)
        }
        // A new or moved session. Lift the old one first.
        if stored.lease != nil { settings.clearAllSettings() }
        stopOwnedMonitoring()
        let name = DeviceActivityName(StudyFocusPolicy.activityPrefix + UUID().uuidString)
        let lease = StudyFocusLease(activity: name.rawValue, deadline: end)
        let model: StudyFocusModel
        do {
            // Register cleanup successfully BEFORE applying any restriction.
            // The lock is not held: this call can wake the extension at once.
            try center.startMonitoring(name, during: schedule(until: end))
            // A process kill after shielding must still leave a readable release
            // lease for the extension. Persist BEFORE shielding.
            model = try update { settle(&$0); $0.lease = lease }
        } catch {
            // A failure must not leave a shield without a durable release lease.
            settings.clearAllSettings()
            center.stopMonitoring([name])
            _ = try? update { settle(&$0); $0.enabled = false; $0.lease = nil }
            throw error
        }
        shield(model.selection)
        // The extension may have released this lease (its deadline passed) while
        // the shield was going on. A shield never outlives its lease.
        if let latest = try? current(), latest.lease != lease {
            settings.clearAllSettings()
            return (status(latest, authorized: authorized), latest.lease?.deadline)
        }
        // The deadline passed before the lease was on record: the extension's
        // callback then found no lease to release and will not come again.
        if Date() >= end {
            lift(lease)
            var lapsed = model
            lapsed.lease = nil
            let recorded = (try? update { if $0.lease == lease { $0.lease = nil } }) != nil
            // If the lease could not be removed, the expiry timer retries at once.
            return (status(lapsed, authorized: authorized), recorded ? nil : end)
        }
        return (status(model, authorized: authorized), end)
    }

    static func setEnabled(owner: String?, enabled: Bool, authorized: Bool) throws -> (status: [String: Any], deadline: Date?) {
        let stored = try liftingOnFailure(!enabled) { try current() }
        // A late request from another signed-in scope must not disturb the
        // current student's lease.
        guard let owner, owner == stored.owner else { throw Failure.wrongOwner }
        if enabled, !authorized || selectionCount(stored) == 0 {
            // A refused switch leaves blocking off and nothing shielded.
            _ = try? apply({ $0.enabled = false; $0.lease = nil }, to: stored)
            throw authorized ? Failure.noSelection : Failure.unauthorized
        }
        let model = try liftingOnFailure(!enabled) {
            try apply({ model in
                if !enabled { model.lease = nil }
                model.enabled = enabled
            }, to: stored)
        }
        return (status(model, authorized: authorized), model.lease?.deadline)
    }

    /// Saves the apps chosen in the picker; nil when the student cancelled.
    static func choose(_ selection: FamilyActivitySelection?, owner: String, authorized: Bool) throws -> (status: [String: Any], deadline: Date?) {
        let stored = try current()
        guard stored.owner == owner else { throw Failure.wrongOwner }
        guard let selection else { return (status(stored, authorized: authorized), stored.lease?.deadline) }
        let model = try apply({ model in
            model.lease = nil
            model.selection = selection
            model.enabled = selectionCount(model) > 0
        }, to: stored)
        return (status(model, authorized: authorized), model.lease?.deadline)
    }

    // MARK: Monitor extension

    /// An interval callback releases its own lease once its deadline has passed.
    /// It never waits long for the lock: if the app holds it, the state is left
    /// for the app, which releases a lapsed lease when it next reconciles.
    static func intervalEnded(_ name: DeviceActivityName) {
        let released = try? locked(waitingUpTo: extensionWait) { directory -> Bool in
            var model: StudyFocusModel
            if let stored = load(directory) {
                guard StudyFocusPolicy.shouldRelease(activity: name.rawValue, currentActivity: stored.lease?.activity,
                                                     deadline: stored.lease?.deadline, now: Date()) else { return false }
                model = stored
            } else {
                // Unreadable: it may hide a lease.
                model = StudyFocusModel()
            }
            // The one Screen Time call made under the lock. Checking the lease and
            // clearing in one hold means an old interval callback cannot clear a
            // newer session: the app writes a new lease under the lock before it
            // shields, so this check either sees that lease or clears first.
            settings.clearAllSettings()
            model.lease = nil
            try? persist(model, in: directory)
            return true
        }
        // Outside the lock, and only this callback's own activity.
        if released == true { center.stopMonitoring([name]) }
    }
}
