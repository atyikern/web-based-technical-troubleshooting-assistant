import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "SignalTrace — SIP Log Analyzer",
  description: "Local, deterministic SIP troubleshooting from plain-text logs.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
