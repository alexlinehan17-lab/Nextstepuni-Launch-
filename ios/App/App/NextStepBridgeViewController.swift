//
//  NextStepBridgeViewController.swift
//
//  The app's Capacitor view controller (Main.storyboard points at it). Capacitor
//  only auto-registers the plugins `cap sync` lists from node_modules
//  (capacitor.config.json packageClassList), so plugins that live in this
//  target are registered here, before the web app loads.
//
//  It also owns the colour behind the web page (NativeBackgroundPlugin, below).
//
//  SPDX-License-Identifier: Apache-2.0
//

import UIKit
import WebKit
import Capacitor

class NextStepBridgeViewController: CAPBridgeViewController {

    override func capacitorDidLoad() {
        super.capacitorDidLoad()
        // Until the web app names its page's colour, the colour behind the page is the launch screen's
        // (LaunchBackground: white, or the dark page #181818 when the phone is in dark mode), so a dark
        // launch shows no white before the first paint. It replaces capacitor.config's fixed white.
        paintBehindPage(UIColor(named: "LaunchBackground") ?? .white)
        bridge?.registerPluginInstance(StudyLiveActivityPlugin())
        bridge?.registerPluginInstance(StudyFocusPlugin())
        bridge?.registerPluginInstance(NativeBackgroundPlugin())
        #if DEBUG
        installStudyTimerDemo()
        #endif
    }

    /// The layers behind the web page, which show wherever the page does not paint: in dark mode the
    /// keyboard's two rounded bottom corners showed them white (owner, 7 Dec 2026: "fix that white
    /// corner problem"). The bridge's `view` is the web view itself (CAPBridgeViewController.loadView).
    /// Main thread only.
    func paintBehindPage(_ color: UIColor) {
        guard let webView else { return }
        webView.backgroundColor = color
        webView.scrollView.backgroundColor = color
        webView.underPageBackgroundColor = color
    }

    #if DEBUG
    /// Simulator check without signing in (Debug builds only; compiled out of
    /// Release). Launch with
    ///   -NSUStudyTimerDemo '{"notifyIn":45,"remaining":1110,"mode":"running"}'
    /// and the web app (services/studyTimerDemo.ts, which also only runs in a
    /// Debug native build) schedules a sample "Time's up" notification and
    /// starts a sample Live Activity through the same code students use.
    private func installStudyTimerDemo() {
        // Read the raw argument: UserDefaults would parse "{...}" as a plist.
        let arguments = ProcessInfo.processInfo.arguments
        guard let flag = arguments.firstIndex(of: "-NSUStudyTimerDemo"), flag + 1 < arguments.count,
              let data = arguments[flag + 1].data(using: .utf8),
              let object = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              let json = try? JSONSerialization.data(withJSONObject: object),
              let source = String(data: json, encoding: .utf8) else { return }
        let script = WKUserScript(source: "window.__NSU_STUDY_TIMER_DEMO__ = \(source);",
                                  injectionTime: .atDocumentStart,
                                  forMainFrameOnly: true)
        webView?.configuration.userContentController.addUserScript(script)
    }
    #endif
}

/// `NativeBackground.setColor({ color: '#181818' })`: the web app gives the colour its page paints
/// whenever the theme changes (services/nativeBackground.ts), and the layers behind the page take it.
@objc(NativeBackgroundPlugin)
public class NativeBackgroundPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "NativeBackgroundPlugin"
    public let jsName = "NativeBackground"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "setColor", returnType: CAPPluginReturnPromise),
    ]

    @objc func setColor(_ call: CAPPluginCall) {
        guard let hex = call.getString("color"), hex.hasPrefix("#"),
              let color = UIColor.capacitor.color(fromHex: hex) else {
            call.reject("color must be #rrggbb")
            return
        }
        DispatchQueue.main.async { [weak self] in
            (self?.bridge?.viewController as? NextStepBridgeViewController)?.paintBehindPage(color)
            call.resolve()
        }
    }
}
