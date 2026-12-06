import Foundation
import UIKit
import SwiftUI
import Combine
import Capacitor
import FamilyControls
import ManagedSettings

@objc(StudyFocusPlugin)
public class StudyFocusPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "StudyFocusPlugin"
    public let jsName = "StudyFocus"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "sync", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "configure", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "setEnabled", returnType: CAPPluginReturnPromise),
    ]
    // Main thread only: the timer, the picker and the student it belongs to.
    private var expiry: Timer?
    private var permission: AnyCancellable?
    private var picker: UIViewController?
    private var pickerCall: CAPPluginCall?
    private var owner: String?
    private var generation = UUID()
    /// Every StudyFocusStore call runs here, one at a time and in the order the
    /// requests arrived (each request passes through the main thread first), and
    /// never on the main thread: Screen Time requests can wait on system
    /// services and on the monitor extension, and the web view must keep
    /// answering taps meanwhile. Only the picker is shown from the main thread.
    private let work = DispatchQueue(label: "com.nextstepuni.app.studyfocus", qos: .userInitiated)
    private var reconcileRetries = 0 // work queue only
    private static let unavailable: [String: Any] = ["available": false, "authorized": false, "enabled": false, "active": false, "selectionCount": 0]

    @available(iOS 16.0, *)
    private static var authorized: Bool { AuthorizationCenter.shared.authorizationStatus == .approved }

    override public func load() {
        guard #available(iOS 16.0, *) else { return }
        NotificationCenter.default.addObserver(self, selector: #selector(reconcile), name: UIApplication.didBecomeActiveNotification, object: nil)
        permission = AuthorizationCenter.shared.$authorizationStatus.dropFirst().receive(on: DispatchQueue.main).sink { [weak self] _ in self?.reconcile() }
        DispatchQueue.main.async { [weak self] in self?.queueReconcile(atLaunch: true) }
    }

    /// Main thread: on becoming active, on a permission change and at the deadline.
    @objc private func reconcile() { queueReconcile(atLaunch: false) }

    private func queueReconcile(atLaunch: Bool) {
        guard #available(iOS 16.0, *) else { return }
        let authorized = Self.authorized
        work.async { [weak self] in
            guard let self, StudyFocusStore.available else { return }
            do {
                let deadline = try StudyFocusStore.reconcile(authorized: authorized, atLaunch: atLaunch)
                self.reconcileRetries = 0
                self.armExpiry(until: deadline)
            } catch {
                // The file stayed busy or a write failed: try again shortly, a few times.
                guard self.reconcileRetries < 10 else { return }
                self.reconcileRetries += 1
                self.armExpiry(until: Date().addingTimeInterval(1))
            }
        }
    }

    /// From the work queue: one main-thread timer that reconciles at the deadline.
    private func armExpiry(until deadline: Date?) {
        DispatchQueue.main.async { [weak self] in
            guard let self else { return }
            self.expiry?.invalidate()
            self.expiry = nil
            if let deadline {
                self.expiry = Timer.scheduledTimer(withTimeInterval: max(0.1, deadline.timeIntervalSinceNow), repeats: false) { [weak self] _ in self?.reconcile() }
            }
        }
    }

    /// Runs `body` on the work queue, behind every earlier request.
    private func onWork<T>(_ body: @escaping () throws -> T) async throws -> T {
        try await withCheckedThrowingContinuation { continuation in
            work.async { continuation.resume(with: Result(catching: body)) }
        }
    }

    @objc func sync(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            guard #available(iOS 16.0, *) else { call.resolve(Self.unavailable); return }
            let nextOwner = call.getString("owner")
            if self.owner != nextOwner {
                self.owner = nextOwner
                self.generation = UUID()
                self.picker?.dismiss(animated: false)
                self.picker = nil
                self.pickerCall?.reject("The signed-in student changed.")
                self.pickerCall = nil
            }
            let deadline = call.getDouble("deadline").map { Date(timeIntervalSince1970: $0 / 1000) }
            let authorized = Self.authorized
            self.work.async {
                guard StudyFocusStore.available else { call.resolve(Self.unavailable); return }
                do {
                    let result = try StudyFocusStore.sync(owner: nextOwner, deadline: deadline, authorized: authorized)
                    call.resolve(result.status)
                    self.armExpiry(until: result.deadline)
                } catch { call.reject("App blocking could not start. Restrictions have been cleared.", nil, error) }
            }
        }
    }

    @objc func setEnabled(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            guard #available(iOS 16.0, *) else { call.resolve(Self.unavailable); return }
            let authorized = Self.authorized
            self.work.async {
                guard StudyFocusStore.available else { call.resolve(Self.unavailable); return }
                do {
                    let result = try StudyFocusStore.setEnabled(owner: call.getString("owner"), enabled: call.getBool("enabled") ?? false, authorized: authorized)
                    call.resolve(result.status)
                    self.armExpiry(until: result.deadline)
                } catch { call.reject("Could not change app blocking.", nil, error) }
            }
        }
    }

    @objc func configure(_ call: CAPPluginCall) {
        Task { @MainActor in
            guard #available(iOS 16.0, *), StudyFocusStore.available else { call.resolve(Self.unavailable); return }
            guard let requestedOwner = call.getString("owner"), requestedOwner == self.owner,
                  self.pickerCall == nil else { call.reject("App selection is unavailable."); return }
            let requestedGeneration = self.generation
            do {
                // Only a student's explicit tap reaches this request.
                if AuthorizationCenter.shared.authorizationStatus != .approved {
                    try await AuthorizationCenter.shared.requestAuthorization(for: .individual)
                }
                guard self.owner == requestedOwner, self.generation == requestedGeneration else {
                    call.reject("The signed-in student changed."); return
                }
                let selection = try await self.onWork { try StudyFocusStore.current().selection }
                guard self.owner == requestedOwner, self.generation == requestedGeneration else {
                    call.reject("The signed-in student changed."); return
                }
                let view = StudyFocusPicker(selection: selection) { [weak self] chosen in
                    guard let self else { return }
                    self.picker?.dismiss(animated: true)
                    self.picker = nil
                    self.pickerCall = nil
                    guard self.owner == requestedOwner, self.generation == requestedGeneration else { call.reject("The signed-in student changed."); return }
                    self.save(chosen, owner: requestedOwner, call: call)
                }
                guard let presenter = self.bridge?.viewController, presenter.presentedViewController == nil else {
                    call.reject("Close the current dialog before choosing apps."); return
                }
                let hosting = UIHostingController(rootView: view)
                hosting.isModalInPresentation = true
                self.picker = hosting
                self.pickerCall = call
                presenter.present(hosting, animated: true)
            } catch { call.reject("Screen Time access was not granted.", nil, error) }
        }
    }

    /// Main thread, from the picker: saves the choice behind every earlier request.
    @available(iOS 16.0, *)
    private func save(_ chosen: FamilyActivitySelection?, owner: String, call: CAPPluginCall) {
        let authorized = Self.authorized
        work.async {
            do {
                let result = try StudyFocusStore.choose(Self.explicit(chosen), owner: owner, authorized: authorized)
                call.resolve(result.status)
                self.armExpiry(until: result.deadline)
            } catch { call.reject("Could not save the selected apps.", nil, error) }
        }
    }

    /// The picker's choice as it is stored (nil when cancelled).
    @available(iOS 16.0, *)
    private static func explicit(_ chosen: FamilyActivitySelection?) -> FamilyActivitySelection? {
        guard let chosen else { return nil }
        // Materialise expanded category choices as explicit
        // tokens before dropping the category selection.
        var explicit = FamilyActivitySelection(includeEntireCategory: true)
        explicit.applicationTokens = chosen.applicationTokens
        explicit.webDomainTokens = chosen.webDomainTokens
        // Exclude our own app when the system exposes its token.
        // The remaining opaque tokens stay on this device.
        if let token = Application(bundleIdentifier: "com.nextstepuni.app").token { explicit.applicationTokens.remove(token) }
        return explicit
    }

    deinit {
        expiry?.invalidate()
        NotificationCenter.default.removeObserver(self)
    }
}

@available(iOS 16.0, *)
private struct StudyFocusPicker: View {
    @State var selection: FamilyActivitySelection
    @State private var overLimit = false
    let finish: (FamilyActivitySelection?) -> Void
    var body: some View {
        NavigationStack {
            FamilyActivityPicker(selection: $selection)
                .navigationTitle("Distracting apps")
                .navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement: .cancellationAction) { Button("Cancel") { finish(nil) } }
                    ToolbarItem(placement: .confirmationAction) {
                        Button("Done") {
                            if selection.applicationTokens.count > 50 || selection.webDomainTokens.count > 50 { overLimit = true }
                            else { finish(selection) }
                        }
                    }
                }
                .alert("Choose fewer apps", isPresented: $overLimit) {
                    Button("OK", role: .cancel) {}
                } message: {
                    Text("Choose up to 50 apps and 50 websites. Expand a category to choose individual apps and keep your study tools available.")
                }
        }
    }
}
