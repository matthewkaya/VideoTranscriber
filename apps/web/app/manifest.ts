import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "CourseMigrate",
    short_name: "CourseMigrate",
    description: "Invite-only educational content migration workspace",
    start_url: "/dashboard",
    display: "standalone",
    background_color: "#f7f2e8",
    theme_color: "#124f44",
    icons: [
      {
        src: "/icon.svg",
        sizes: "any",
        type: "image/svg+xml",
      },
    ],
  };
}
