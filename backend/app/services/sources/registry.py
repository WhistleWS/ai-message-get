class SourceRegistry:
    def classify(self, source: str) -> str:
        if source == "github":
            return "official_api"
        if source in {"arxiv", "hackernews", "blog", "rss"}:
            return "rss_or_public"
        return "unstable_or_restricted"
