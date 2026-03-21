import type { Metadata } from "next";
import { Newsreader, Space_Grotesk } from "next/font/google";

import { Providers } from "@/components/providers";

import "./globals.css";

const headingFont = Newsreader({
  subsets: ["latin"],
  variable: "--font-heading",
});

const bodyFont = Space_Grotesk({
  subsets: ["latin"],
  variable: "--font-body",
});

export const metadata: Metadata = {
  title: "CourseMigrate",
  description: "Invite-only educational migration and indexing workspace",
  applicationName: "CourseMigrate",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={`${headingFont.variable} ${bodyFont.variable} font-[var(--font-body)]`}>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
