import AppKit
import Foundation

guard CommandLine.arguments.count >= 2 else {
    FileHandle.standardError.write(Data("usage: watch_activation executable [args...]\n".utf8))
    exit(2)
}

let process = Process()
process.executableURL = URL(fileURLWithPath: CommandLine.arguments[1])
process.arguments = Array(CommandLine.arguments.dropFirst(2))
let workspace = NSWorkspace.shared
var activations = 0
let observer = workspace.notificationCenter.addObserver(
    forName: NSWorkspace.didActivateApplicationNotification, object: nil, queue: .main
) { note in
    if (note.userInfo?[NSWorkspace.applicationUserInfoKey] as? NSRunningApplication)?.processIdentifier == process.processIdentifier {
        activations += 1
    }
}
try process.run()
var frontmostSamples = 0
while process.isRunning {
    if workspace.frontmostApplication?.processIdentifier == process.processIdentifier { frontmostSamples += 1 }
    RunLoop.current.run(until: Date(timeIntervalSinceNow: 0.012))
}
workspace.notificationCenter.removeObserver(observer)
FileHandle.standardError.write(Data("APP_ACTIVATIONS \(activations) FRONTMOST_SAMPLES \(frontmostSamples)\n".utf8))
exit(process.terminationStatus)
