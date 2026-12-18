// Apple's on-device subject lifting (Vision, the same model Photos uses) from the command line.
//   vision_mask <in.png|jpg> <out_mask.png>      writes an 8-bit grey mask at the image's size
import Vision
import AppKit
import CoreImage
let a = CommandLine.arguments
guard a.count == 3, let img = NSImage(contentsOf: URL(fileURLWithPath: a[1])),
      let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("usage: vision_mask in out"); exit(1) }
let req = VNGenerateForegroundInstanceMaskRequest()
let h = VNImageRequestHandler(cgImage: cg, options: [:])
try h.perform([req])
guard let r = req.results?.first else { print("no subject found"); exit(2) }
let buf = try r.generateScaledMaskForImage(forInstances: r.allInstances, from: h)
try CIContext().writePNGRepresentation(of: CIImage(cvPixelBuffer: buf), to: URL(fileURLWithPath: a[2]),
                                       format: .L8, colorSpace: CGColorSpaceCreateDeviceGray())
