//
//  WelcomePage.swift
//  HoopVision
//

import SwiftUI

struct WelcomePage: View {
    var body: some View {
        NavigationStack {
            VStack(spacing: 32) {
                Spacer()

                // Hero Icon & App Title
                VStack(spacing: 16) {
                    ZStack {
                        Circle()
                            .fill(Color.orange.opacity(0.15))
                            .frame(width: 110, height: 110)

                        Image(systemName: "basketball.fill")
                            .font(.system(size: 56))
                            .foregroundStyle(.orange)
                    }

                    Text("HoopVision")
                        .font(.largeTitle.bold())

                    Text("Break down your jump shot, track your mechanics, and level up your game.")
                        .font(.body)
                        .foregroundStyle(.secondary)
                        .multilineTextAlignment(.center)
                        .padding(.horizontal)
                }

                // Quick Feature Highlights
                VStack(alignment: .leading, spacing: 18) {
                    FeatureRow(
                        icon: "video.fill",
                        title: "Upload Your Clips",
                        subtitle: "Pick any shooting video straight from your camera roll."
                    )

                    FeatureRow(
                        icon: "figure.basketball",
                        title: "Mechanics Breakdown",
                        subtitle: "Analyze your release angle, balance, and follow-through."
                    )

                    FeatureRow(
                        icon: "chart.line.uptrend.xyaxis",
                        title: "Actionable Feedback",
                        subtitle: "Get instant tips to build a more consistent shot."
                    )
                }
                .padding()
                .background(Color(.secondarySystemBackground))
                .clipShape(RoundedRectangle(cornerRadius: 16))

                Spacer()

                // Get Started Button -> Goes to ContentView (Video Picker)
                NavigationLink {
                    ContentView()
                } label: {
                    Text("Get Started")
                        .font(.headline)
                        .padding()
                        .frame(maxWidth: .infinity)
                        .background(Color.orange)
                        .foregroundStyle(.white)
                        .clipShape(RoundedRectangle(cornerRadius: 14))
                }
            }
            .padding()
        }
    }
}

// Reusable row for feature highlights
struct FeatureRow: View {
    let icon: String
    let title: String
    let subtitle: String

    var body: some View {
        HStack(alignment: .top, spacing: 14) {
            Image(systemName: icon)
                .font(.title3)
                .foregroundStyle(.orange)
                .frame(width: 28)

            VStack(alignment: .leading, spacing: 2) {
                Text(title)
                    .font(.subheadline.bold())
                Text(subtitle)
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
        }
    }
}

#Preview {
    WelcomePage()
}
