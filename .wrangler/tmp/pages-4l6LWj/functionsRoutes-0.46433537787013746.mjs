import { onRequestGet as __api_gdrive_audio__id__js_onRequestGet } from "/tmp/gkd_v51_toc_wt/functions/api/gdrive-audio/[id].js"
import { onRequest as __assets_diagrams___path___js_onRequest } from "/tmp/gkd_v51_toc_wt/functions/assets/diagrams/[[path]].js"

export const routes = [
    {
      routePath: "/api/gdrive-audio/:id",
      mountPath: "/api/gdrive-audio",
      method: "GET",
      middlewares: [],
      modules: [__api_gdrive_audio__id__js_onRequestGet],
    },
  {
      routePath: "/assets/diagrams/:path*",
      mountPath: "/assets/diagrams",
      method: "",
      middlewares: [],
      modules: [__assets_diagrams___path___js_onRequest],
    },
  ]