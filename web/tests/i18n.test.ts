import { describe, expect, it } from "vitest";

import { getSectionCopy, getSourceLabel, getUiCopy, getViewTitle, localizeText } from "@/lib/i18n";

describe("i18n", () => {
  it("returns localized chrome copy", () => {
    expect(getUiCopy("zh").myFeed).toBe("我的订阅");
    expect(getUiCopy("en").myFeed).toBe("My Feed");
    expect(getUiCopy("zh").sections).toBe("分区");
    expect(getUiCopy("en").refresh).toBe("Refresh");
    expect(getUiCopy("zh").themeLabel).toBe("主题");
  });

  it("returns localized section labels", () => {
    expect(getSectionCopy("community", "zh").title.zh).toBe("社区");
    expect(getSectionCopy("papers", "en").title.en).toBe("Papers");
    expect(getSectionCopy("papers", "en").description.en).toContain("Research");
  });

  it("returns labels for new community sources", () => {
    expect(getSourceLabel("linuxdo", "en")).toBe("Linux.do");
    expect(getSourceLabel("linux_do", "zh")).toBe("Linux.do");
  });

  it("selects bilingual text by locale", () => {
    expect(localizeText({ en: "Hello", zh: "你好" }, "zh")).toBe("你好");
    expect(localizeText({ en: "Hello", zh: "你好" }, "en")).toBe("Hello");
  });

  it("localizes the inbox title", () => {
    expect(
      getViewTitle(
        {
          q: "",
          sort: "newest",
          source: "all",
          section: "all",
          view: "bookmarks",
          bookmarked: true,
          folder: "Inbox",
          window: "all",
          lang: "zh"
        },
        "zh"
      )
    ).toBe("收件箱");
  });

  it("localizes linux.do source titles", () => {
    expect(
      getViewTitle(
        {
          q: "",
          sort: "newest",
          source: "linuxdo",
          section: "all",
          view: "feed",
          bookmarked: false,
          folder: "",
          window: "all",
          lang: "en"
        },
        "en"
      )
    ).toBe("Linux.do");
  });
});
