import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Qytrex Analytics",
  description: "Analyse multi-actifs, construction narrative et signaux argumentés.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="fr" className="dark h-full antialiased">
      <body className="flex min-h-full flex-col">{children}</body>
    </html>
  );
}
