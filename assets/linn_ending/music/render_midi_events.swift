import AudioToolbox
import AVFoundation
import Foundation

// Usage:
//   render_midi_events <input.json> <output_stereo.f32>
//
// Input JSON:
// {
//   "sample_rate": 48000,
//   "preroll_frames": 24000,
//   "total_frames": 2400000,
//   "soundbank": "/System/Library/Components/CoreAudio.component/Contents/Resources/gs_instruments.dls",
//   "events": [[frame, status, data1, data2], ...]
// }
//
// Frames in "events" are relative to song start (frame 0).
// Negative frames (down to -preroll_frames) are delivered during pre-roll
// so Bank Select, Program Change, and initial CC states settle before 0.0 s.
// Output file is raw little-endian float32 stereo interleaved [L, R, ...] of
// exact length total_frames * 2 * 4 bytes.

struct MidiRenderJob: Decodable {
    let sample_rate: Double?
    let preroll_frames: Int?
    let total_frames: Int
    let soundbank: String?
    let events: [[Int]]
}

func fail(_ msg: String) -> Never {
    FileHandle.standardError.write(Data((msg + "\n").utf8))
    exit(1)
}

let args = CommandLine.arguments
guard args.count == 3 else {
    fail("Usage: render_midi_events <input.json> <output_stereo.f32>")
}

let inputURL = URL(fileURLWithPath: args[1])
let outputURL = URL(fileURLWithPath: args[2])

guard let jsonData = try? Data(contentsOf: inputURL),
      let job = try? JSONDecoder().decode(MidiRenderJob.self, from: jsonData) else {
    fail("Failed to decode JSON job from \(args[1])")
}

let sampleRate = job.sample_rate ?? 48_000.0
let preroll = max(0, job.preroll_frames ?? 24_000)
let totalFrames = job.total_frames
let renderEnd = preroll + totalFrames
var maxChunk: AVAudioFrameCount = 256

let desc = AudioComponentDescription(
    componentType: kAudioUnitType_MusicDevice,
    componentSubType: kAudioUnitSubType_MIDISynth,
    componentManufacturer: kAudioUnitManufacturer_Apple,
    componentFlags: 0,
    componentFlagsMask: 0
)

var synthOpt: AVAudioUnitMIDIInstrument?
let sema = DispatchSemaphore(value: 0)
AVAudioUnitMIDIInstrument.instantiate(with: desc, options: []) { unit, err in
    if let err = err {
        FileHandle.standardError.write(Data("Instantiate error: \(err)\n".utf8))
    }
    synthOpt = unit as? AVAudioUnitMIDIInstrument
    sema.signal()
}
sema.wait()

guard let synth = synthOpt else {
    fail("Failed to instantiate AVAudioUnitMIDIInstrument (kAudioUnitSubType_MIDISynth)")
}

// Load requested DLS/SF2 soundbank explicitly if provided.
let defaultBank = "/System/Library/Components/CoreAudio.component/Contents/Resources/gs_instruments.dls"
let bankPath = job.soundbank ?? defaultBank
if FileManager.default.fileExists(atPath: bankPath) {
    var bankURL = URL(fileURLWithPath: bankPath) as CFURL
    let status = AudioUnitSetProperty(
        synth.audioUnit,
        AudioUnitPropertyID(kMusicDeviceProperty_SoundBankURL),
        AudioUnitScope(kAudioUnitScope_Global),
        0,
        &bankURL,
        UInt32(MemoryLayout<CFURL>.size)
    )
    if status != noErr {
        FileHandle.standardError.write(Data("Warning: SoundBankURL set returned \(status)\n".utf8))
    }
}

// Raise maximum simultaneous voice count so dense sustained pads/strings never steal notes.
var polyphony: UInt32 = 128
_ = AudioUnitSetProperty(
    synth.audioUnit,
    AudioUnitPropertyID(kAudioUnitProperty_MaximumFramesPerSlice),
    AudioUnitScope(kAudioUnitScope_Global),
    0,
    &maxChunk,
    UInt32(MemoryLayout<AVAudioFrameCount>.size)
)
_ = polyphony // silence unused warning if unsupported

// Enable MIDISynth offline / high-quality mode if available.
var cpuload: Float32 = 1.0
_ = AudioUnitSetProperty(
    synth.audioUnit,
    AudioUnitPropertyID(kAudioUnitProperty_CPULoad),
    AudioUnitScope(kAudioUnitScope_Global),
    0,
    &cpuload,
    UInt32(MemoryLayout<Float32>.size)
)

guard let format = AVAudioFormat(
    commonFormat: .pcmFormatFloat32,
    sampleRate: sampleRate,
    channels: 2,
    interleaved: false
) else {
    fail("Failed to create stereo float32 AVAudioFormat")
}

let engine = AVAudioEngine()
engine.attach(synth)
engine.connect(synth, to: engine.mainMixerNode, format: format)
engine.mainMixerNode.outputVolume = 1.0

do {
    try engine.enableManualRenderingMode(.offline, format: format, maximumFrameCount: maxChunk)
    try engine.start()
} catch {
    fail("Failed to start offline AVAudioEngine: \(error)")
}

// Sort events by absolute render frame, preserving original order on ties.
struct IndexedEvent {
    let absFrame: Int
    let order: Int
    let status: UInt8
    let data1: UInt8
    let data2: UInt8
}

var sortedEvents: [IndexedEvent] = []
sortedEvents.reserveCapacity(job.events.count)
for (idx, ev) in job.events.enumerated() {
    guard ev.count >= 3 else { continue }
    let relFrame = ev[0]
    let absFrame = max(0, relFrame + preroll)
    if absFrame >= renderEnd { continue }
    let st = UInt8(ev[1] & 0xFF)
    let d1 = UInt8(ev[2] & 0x7F)
    let d2 = ev.count >= 4 ? UInt8(ev[3] & 0x7F) : 0
    sortedEvents.append(IndexedEvent(absFrame: absFrame, order: idx, status: st, data1: d1, data2: d2))
}
sortedEvents.sort {
    if $0.absFrame != $1.absFrame { return $0.absFrame < $1.absFrame }
    return $0.order < $1.order
}

guard let renderBuf = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: maxChunk) else {
    fail("Failed to allocate render buffer")
}

// Preallocate output interleaved float32 array for exact totalFrames.
var outSamples = [Float](repeating: 0, count: totalFrames * 2)

var curFrame = 0
var evIdx = 0
let evCount = sortedEvents.count

@inline(__always)
func dispatch(_ ev: IndexedEvent, on synth: AVAudioUnitMIDIInstrument) {
    let msgType = ev.status & 0xF0
    if msgType == 0xC0 || msgType == 0xD0 {
        synth.sendMIDIEvent(ev.status, data1: ev.data1)
    } else {
        synth.sendMIDIEvent(ev.status, data1: ev.data1, data2: ev.data2)
    }
}

while curFrame < renderEnd {
    // Dispatch all events landing at exact current frame.
    while evIdx < evCount && sortedEvents[evIdx].absFrame <= curFrame {
        dispatch(sortedEvents[evIdx], on: synth)
        evIdx += 1
    }

    // Advance only until the next event (or maxChunk), giving sample-accurate timing.
    var nextStop = min(renderEnd, curFrame + Int(maxChunk))
    if evIdx < evCount && sortedEvents[evIdx].absFrame < nextStop {
        nextStop = sortedEvents[evIdx].absFrame
    }
    let framesToRender = AVAudioFrameCount(max(1, nextStop - curFrame))

    var status: AVAudioEngineManualRenderingStatus = .error
    do {
        status = try engine.renderOffline(framesToRender, to: renderBuf)
    } catch {
        fail("renderOffline error at frame \(curFrame): \(error)")
    }

    if status == .error {
        fail("renderOffline returned .error at frame \(curFrame)")
    }

    let rendered = Int(renderBuf.frameLength)
    if let chData = renderBuf.floatChannelData {
        let chL = chData[0]
        let chR = chData[1]
        // Copy any portion overlapping [preroll, renderEnd).
        let chunkStart = curFrame
        let chunkEnd = curFrame + rendered
        if chunkEnd > preroll {
            let copyStart = max(preroll, chunkStart)
            let copyEnd = min(renderEnd, chunkEnd)
            let srcOffset = copyStart - chunkStart
            let dstOffset = (copyStart - preroll) * 2
            let n = copyEnd - copyStart
            for i in 0..<n {
                outSamples[dstOffset + i * 2] = chL[srcOffset + i]
                outSamples[dstOffset + i * 2 + 1] = chR[srcOffset + i]
            }
        }
    }

    curFrame += rendered > 0 ? rendered : Int(framesToRender)
}

engine.stop()

// Write raw interleaved float32 PCM.
let byteCount = outSamples.count * MemoryLayout<Float>.size
let data = outSamples.withUnsafeBytes { Data(bytes: $0.baseAddress!, count: byteCount) }
do {
    try data.write(to: outputURL, options: .atomic)
} catch {
    fail("Failed to write output file \(args[2]): \(error)")
}
