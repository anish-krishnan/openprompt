import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "OpenPrompt - Prompt Engineering Training",
  description: "Learn prompt engineering by writing prompts that generate working code",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="bg-gray-50 min-h-screen">
        <header className="bg-white shadow-sm border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <h1 className="text-2xl font-bold text-gray-900">
              OpenPrompt
            </h1>
            <p className="text-sm text-gray-600 mt-1">
              Master prompt engineering through code generation challenges
            </p>
          </div>
        </header>
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {children}
        </main>
      </body>
    </html>
  );
}
