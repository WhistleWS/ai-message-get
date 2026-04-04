from collections.abc import Mapping


class SummaryProvider:
    def summarize_bilingual(
        self,
        title: str,
        content: str,
        source_kind: str = "news",
    ) -> Mapping[str, str]:
        raise NotImplementedError

    def summarize(self, title: str, content: str, source_kind: str = "news") -> str:
        return self.summarize_bilingual(title, content, source_kind=source_kind)["summary_zh"]
