import SwiftUI
import FirebaseCore
import GoogleSignIn

@main
struct BioMapApp: App {
    @StateObject private var env = AppEnvironment()
    @AppStorage("appearanceMode") private var appearanceMode: String = "system"
    @Environment(\.scenePhase) private var scenePhase

    init() {
        FirebaseApp.configure()
        BackgroundUpload.register()

        // Configure Google Sign-In with Firebase client ID
        if let clientID = FirebaseApp.app()?.options.clientID {
            GIDSignIn.sharedInstance.configuration = GIDConfiguration(clientID: clientID)
        }

        Task {
            await ModelManager.shared.checkForUpdate()
        }

        // Build the bird-name lookup the annotation moderator uses now, off the
        // main thread, so the first annotation card doesn't pay for it.
        Task.detached(priority: .utility) { _ = AnnotationModerator.shared }

        // Send anything left in the upload queue from last time.
        Task { @MainActor in UploadManager.shared.resume() }
    }

    var body: some Scene {
        WindowGroup {
            ZStack {
                Color(UIColor.systemBackground).ignoresSafeArea()
                if env.isLoggedIn {
                    ContentView()
                } else {
                    LoginView()
                }
            }
            .environmentObject(env)
            .preferredColorScheme(colorScheme(for: appearanceMode))
            // Lock-screen control taps (ControlIntents.swift): route to the camera / recorder.
            .onReceive(NotificationCenter.default.publisher(for: ControlRoute.requested)) { _ in takeControlRoute() }
            .onChange(of: scenePhase) { _, phase in
                if phase == .active { takeControlRoute(); UploadManager.shared.resume() }
                if phase == .background { BackgroundUpload.scheduleIfNeeded() }
            }
            .onAppear { takeControlRoute() }
            .onOpenURL { url in
                if let link = DeepLink(url: url) {
                    env.pendingDeepLink = link
                } else {
                    _ = GIDSignIn.sharedInstance.handle(url)
                }
            }
        }
    }

    private func takeControlRoute() {
        if let route = ControlRoute.takePending(), let link = DeepLink(rawValue: route) {
            env.pendingDeepLink = link
        }
    }

    private func colorScheme(for mode: String) -> ColorScheme? {
        switch mode {
        case "light": return .light
        case "dark": return .dark
        default: return nil
        }
    }
}
