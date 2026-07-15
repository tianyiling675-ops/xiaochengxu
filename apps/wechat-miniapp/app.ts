import { CLOUD_ENV_ID } from "./config/api";

App({
  onLaunch() {
    const wxWithCloud = wx as typeof wx & {
      cloud?: {
        init: (options: { env: string; traceUser?: boolean }) => void;
      };
    };
    if (wxWithCloud.cloud) {
      wxWithCloud.cloud.init({
        env: CLOUD_ENV_ID,
        traceUser: true
      });
    }
  },

  onError(error: string) {
    console.error("[miniapp-error]", error);
  },

  onUnhandledRejection(event: { reason?: unknown }) {
    console.error("[miniapp-unhandled]", event.reason || event);
  },

  globalData: {}
});
