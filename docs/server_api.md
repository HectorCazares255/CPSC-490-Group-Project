# HoopVision demo server: guide for the app

This is a small local server that lets the SwiftUI app send a shooting video and get the
analysis back: the skeleton, the elbow angle, and a ready-made annotated video to play.

It is a **demo prototype**. There is no login and no encryption, so run it only on your own
computer or a trusted network. In our hand checks the elbow angle was 21 to 24 degrees too high
on average, and the response says so in its `note` field. Show that note in the app.

## Run it (on the computer with the Python setup)

The server must run on a computer with Python 3.10 to 3.12 and our pinned requirements. For the
Xcode simulator that is the same Mac. From the repo root:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install flask
brew install ffmpeg          # Mac only, once. Needed for iPhone videos (HEVC, rotation).
python scripts/serve.py
```

It prints two addresses:

- `http://127.0.0.1:8000` works for the **Xcode simulator** running on the same Mac.
- `http://<the Mac's Wi-Fi address>:8000` works for a **real iPhone on the same Wi-Fi**. The server
  prints this address. A firewall prompt may appear: allow it.

Check it from a browser: `http://127.0.0.1:8000/health` should show `{"status":"ok"}`.

## The three endpoints

### `GET /health`
Returns `{"status": "ok"}`. Use it to check that the server is reachable.

### `POST /analyze`
Send a `multipart/form-data` request with one file field named **`video`**. Optional form field
`side` (`auto`, `left` or `right`; default `auto`, which picks the arm the model sees best).
Clips longer than 15 seconds are cut to 15 seconds. **Analysis takes about 5 to 40 seconds**,
so set a long timeout (for example 180 seconds) and show a spinner.

Success (HTTP 200) returns JSON like this (numbers shortened):

```json
{
  "run_id": "45f07f266f1749849c7f4a650ecfb631",
  "side": "right",
  "frames": 450,
  "frames_with_person": 450,
  "frames_with_angle": 450,
  "most_bent":     {"frame": 356, "time_s": 11.867, "angle_deg": 58.6},
  "most_straight": {"frame": 11,  "time_s": 0.367,  "angle_deg": 178.9},
  "reference_range_deg": [50, 69],
  "note": "Prototype estimate: can be 20+ degrees off (21-24 degrees too high on average in our hand checks)",
  "angle_deg_per_frame": [100.1, 99.4, "..."],
  "annotated_video_url": "/results/45f07f.../annotated.mp4",
  "plot_url": "/results/45f07f.../plot.png",
  "elapsed_s": 38.0
}
```

- `angle_deg_per_frame` has one entry per frame, and an entry is `null` when the arm could not be
  measured in that frame.
- `reference_range_deg` is the typical early-shot elbow range from the research
  (docs/target_angle_ranges.md). It is a typical range, not a strict rule.

Errors come back as JSON `{"error": "..."}` with HTTP **400** (missing file or bad `side`) or
**422** (the video could not be read, or no person or arm was found). Show the message to the
user as it is.

### `GET /results/<run_id>/<name>`
`name` is `annotated.mp4` (the video with the skeleton and live elbow angle), `plot.png` (the
angle over time) or `summary.json`. Build the full address from the server address plus the
`annotated_video_url` or `plot_url` from the response.

## Swift starter (not compiled or tested: treat it as a starting point)

This uses `async`/`await`, so it needs iOS 15 or newer. `videoURL` is the temporary file your
`Movie: Transferable` already copies the picked video to.

```swift
import Foundation

struct AnalysisResult: Decodable {
    struct Moment: Decodable { let frame: Int; let time_s: Double; let angle_deg: Double }
    let side: String
    let frames: Int
    let frames_with_person: Int
    let most_bent: Moment
    let most_straight: Moment
    let reference_range_deg: [Int]
    let note: String
    let annotated_video_url: String
}

struct ServerError: Decodable { let error: String }

enum AnalysisFailure: LocalizedError {
    case server(String)
    case badResponse
    var errorDescription: String? {
        switch self {
        case .server(let message): return message
        case .badResponse: return "The server sent an unexpected reply."
        }
    }
}

func analyze(videoURL: URL, server: URL) async throws -> AnalysisResult {
    var request = URLRequest(url: server.appendingPathComponent("analyze"))
    request.httpMethod = "POST"
    request.timeoutInterval = 180
    let boundary = "Boundary-\(UUID().uuidString)"
    request.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")

    var body = Data()
    body.append(Data("--\(boundary)\r\n".utf8))
    body.append(Data("Content-Disposition: form-data; name=\"video\"; filename=\"clip.mov\"\r\n".utf8))
    body.append(Data("Content-Type: video/quicktime\r\n\r\n".utf8))
    body.append(try Data(contentsOf: videoURL))
    body.append(Data("\r\n--\(boundary)--\r\n".utf8))

    let (data, response) = try await URLSession.shared.upload(for: request, from: body)
    guard let http = response as? HTTPURLResponse else { throw AnalysisFailure.badResponse }
    if http.statusCode == 200 {
        return try JSONDecoder().decode(AnalysisResult.self, from: data)
    }
    if let failure = try? JSONDecoder().decode(ServerError.self, from: data) {
        throw AnalysisFailure.server(failure.error)
    }
    throw AnalysisFailure.badResponse
}
```

To play the annotated video with AVKit:

```swift
import AVKit

let server = URL(string: "http://127.0.0.1:8000")!          // simulator; use the Wi-Fi address on a real iPhone
let videoAddress = URL(string: result.annotated_video_url, relativeTo: server)!
let player = AVPlayer(url: videoAddress)                     // show it with VideoPlayer(player: player)
```

## If the app cannot connect

- **"The server is not reachable":** open `http://127.0.0.1:8000/health` in the Mac's browser
  first. If that works, the server is fine and the app's address is wrong.
- **Real iPhone only:** the phone and the Mac must be on the same Wi-Fi, and the Mac's firewall
  must allow the connection.
- **Blocked "insecure" connection:** iOS dislikes plain `http`. Addresses made of numbers
  (`127.0.0.1`, `192.168...`) are normally allowed. If the connection is still refused, add
  `NSAllowsLocalNetworking = YES` under `NSAppTransportSecurity` in the app's Info settings.
- **A timeout:** analysis of a long clip can take 30 to 40 seconds. Keep the timeout long.
- **422 "Could not read this video":** try a shorter clip with the whole body in view.

## Where the files go

Each request gets its own folder under `data/server_runs/<run_id>/` with the uploaded video and
the results. Keep `data/server_runs/` out of git by adding it to `.gitignore`. Delete old runs
whenever you like.
