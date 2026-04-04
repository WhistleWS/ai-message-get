import Link from "next/link";
import React from "react";

export default function NotFound() {
  return (
    <main
      style={{
        minHeight: "100vh",
        display: "grid",
        placeItems: "center",
        padding: "40px",
        background: "#0f202b",
        color: "#e8f1f6"
      }}
    >
      <div style={{ maxWidth: "520px", textAlign: "center" }}>
        <p style={{ margin: 0, opacity: 0.65, letterSpacing: "0.12em", textTransform: "uppercase" }}>404</p>
        <h1 style={{ margin: "16px 0 12px", fontSize: "clamp(2.2rem, 6vw, 4rem)" }}>Page not found</h1>
        <p style={{ margin: 0, lineHeight: 1.7, opacity: 0.82 }}>
          The page you requested does not exist in this workspace.
        </p>
        <Link
          href="/"
          style={{
            display: "inline-flex",
            marginTop: "24px",
            padding: "12px 18px",
            borderRadius: "999px",
            border: "1px solid rgba(232, 241, 246, 0.22)",
            color: "inherit",
            textDecoration: "none"
          }}
        >
          Back to Pulse
        </Link>
      </div>
    </main>
  );
}
