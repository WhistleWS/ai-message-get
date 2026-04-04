from app.services.scoring import source_kind_for


class SourceRegistry:
    def classify(self, source: str) -> str:
        return source_kind_for(source)
