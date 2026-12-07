    //
    //  AnalysisService.swift
    //  HoopVision
    //
    //  Sends the chosen video to the HoopVision demo server and decodes the reply.
    //  Draft: not yet built in Xcode, so fix any small errors when you first build it.
    //

    import Foundation

    enum Server {
        // Xcode simulator: the Mac running scripts/serve.py. Real iPhone: use the Mac's Wi-Fi address.
        static let baseURL = URL(string: "http://127.0.0.1:8000")!
    }

    struct AnalysisResult: Decodable {
        struct Moment: Decodable {
            let frame: Int
            let time_s: Double
            let angle_deg: Double
        }
        let side: String
        let frames: Int
        let frames_with_person: Int
        let most_bent: Moment
        let most_straight: Moment
        let reference_range_deg: [Int]
        let note: String
        let annotated_video_url: String
        let fps_time_s: Double?                  // time of the second frame = the time between frames
        let angle_deg_per_frame: [Double?]?      // one smoothed elbow angle per frame (null where unmeasured)
    }

    private struct ServerError: Decodable { let error: String }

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

    func analyze(videoURL: URL) async throws -> AnalysisResult {
        var request = URLRequest(url: Server.baseURL.appendingPathComponent("analyze"))
        request.httpMethod = "POST"
        request.timeoutInterval = 180          // analysis takes 5 to 40 seconds
        let boundary = "Boundary-\(UUID().uuidString)"
        request.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")

        var body = Data()
        body.append(Data("--\(boundary)\r\n".utf8))
        body.append(Data("Content-Disposition: form-data; name=\"video\"; filename=\"clip.mp4\"\r\n".utf8))
        body.append(Data("Content-Type: application/octet-stream\r\n\r\n".utf8))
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
