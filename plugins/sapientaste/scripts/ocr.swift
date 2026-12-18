// OCR with Apple Vision: prints JSON [[text, x0, y0, x1, y1], ...] in image pixels (top-left origin), one line per
// recognised text line. Usage: ocr <image> [<image> ...]  -> one JSON array per image, one per output line.
import Foundation
import Vision
import AppKit

for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        print("[]"); continue
    }
    let W = Double(cg.width), H = Double(cg.height)
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    var out: [[Any]] = []
    for obs in req.results ?? [] {
        guard let cand = obs.topCandidates(1).first else { continue }
        let b = obs.boundingBox   // normalised, bottom-left origin
        out.append([cand.string, Int(b.minX * W), Int((1 - b.maxY) * H), Int(b.maxX * W), Int((1 - b.minY) * H)])
    }
    let data = try! JSONSerialization.data(withJSONObject: out)
    print(String(data: data, encoding: .utf8)!)
}
