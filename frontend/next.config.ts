import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // No rewrites - API client connects directly to backend
  // This allows network access to work properly
};

export default nextConfig;
