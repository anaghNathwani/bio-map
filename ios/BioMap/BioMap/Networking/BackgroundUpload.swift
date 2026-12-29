import BackgroundTasks

/// Sends the upload queue while the app isn't open: iOS wakes it when there is a network connection again. iOS chooses
/// the moment (it can be hours), and never does it for an app the person has swiped away; opening the app always sends
/// whatever is left.
enum BackgroundUpload {
    /// Must match BGTaskSchedulerPermittedIdentifiers in project.yml.
    static let identifier = "com.biomap.BioMap.upload"

    /// Call once, before the app finishes launching.
    static func register() {
        BGTaskScheduler.shared.register(forTaskWithIdentifier: identifier, using: .main) { task in
            let work = Task { @MainActor in
                await UploadManager.shared.drain()
                guard !Task.isCancelled else { return }
                scheduleIfNeeded()
                task.setTaskCompleted(success: UploadManager.shared.activeCount == 0)
            }
            task.expirationHandler = {
                work.cancel()
                Task { @MainActor in scheduleIfNeeded() }
                task.setTaskCompleted(success: false)
            }
        }
    }

    /// Asks iOS for a wake-up, if anything is still waiting.
    @MainActor
    static func scheduleIfNeeded() {
        guard UploadManager.shared.activeCount > 0 else { return }
        let request = BGProcessingTaskRequest(identifier: identifier)
        request.requiresNetworkConnectivity = true
        try? BGTaskScheduler.shared.submit(request)     // fails harmlessly on the simulator
    }
}
