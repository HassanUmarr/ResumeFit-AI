import "./globals.css";

export const metadata = {
  title: "ResumeFit AI",
  description: "Field-specific resume evaluator for students",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-gray-50 text-gray-900">{children}</body>
    </html>
  );
}