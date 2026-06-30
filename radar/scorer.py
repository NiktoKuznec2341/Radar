from datetime import datetime, timezone


class TrendScorer:
    """Оценка перспективности проекта."""

    def score(self, project: dict) -> dict:

        score = 0

        # Есть сайт
        if project.get("homepage"):
            score += 20

        # Есть GitHub Topics
        if project.get("topics"):
            score += 15

        stars = project.get("stars", 0)

        if stars >= 50:
            score += 10

        if stars >= 100:
            score += 10

        if stars >= 500:
            score += 10

        description = project.get("description", "")

        if len(description) >= 80:
            score += 10

        topics = [t.lower() for t in project.get("topics", [])]

        ai_topics = {
            "ai",
            "llm",
            "gpt",
            "rag",
            "agent",
            "generative-ai",
        }

        if any(topic in ai_topics for topic in topics):
            score += 20

        updated = project.get("updated")

        if updated:
            try:
                dt = datetime.fromisoformat(
                    updated.replace("Z", "+00:00")
                )

                days = (
                    datetime.now(timezone.utc) - dt
                ).days

                if days <= 7:
                    score += 5

            except Exception:
                pass

        project["trend_score"] = score

        return project