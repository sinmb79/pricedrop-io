import type { Metadata } from "next";
import { Geist } from "next/font/google";
import Header from "@/components/Header";
import "./globals.css";

const geist = Geist({
  variable: "--font-geist",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "PriceDrop - Deal Feed",
  description: "Korean market price drop tracker. Naver Shopping deals detected automatically.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ko" className={`${geist.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col bg-gray-50 font-sans">
        <Header />
        <main className="mx-auto w-full max-w-5xl flex-1 px-4 py-6">
          {children}
        </main>
        <footer className="border-t border-gray-100 bg-white py-4 text-center text-xs text-gray-400">
          PriceDrop MVP &middot; Naver Shopping &rarr; SQLite &rarr; Telegram
        </footer>
      </body>
    </html>
  );
}
