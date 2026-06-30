class OpportunityFinder:
    """
    Формирует краткое коммерческое описание проекта
    до передачи его в Gemini.
    """

    AI_KEYWORDS = {
        "ai",
        "llm",
        "gpt",
        "agent",
        "rag",
        "automation",
        "workflow",
        "voice",
        "vision",
        "assistant",
    }

    def enrich(self, project: dict) -> dict:

        opportunities = []

        topics = [
            t.lower()
            for t in project.get("topics", [])
        ]

        if any(t in self.AI_KEYWORDS for t in topics):
            opportunities.append(
                "Использует современные технологии искусственного интеллекта."
            )

        if project.get("homepage"):
            opportunities.append(
                "Имеет официальный сайт и потенциальную коммерческую модель."
            )

        stars = project.get("stars", 0)

        if stars >= 300:
            opportunities.append(
                "Проект уже получил большое внимание сообщества."
            )

        if stars >= 1000:
            opportunities.append(
                "Очень быстро набирает популярность."
            )

        if not opportunities:
            opportunities.append(
                "Проект находится на ранней стадии развития."
            )

        project["opportunity"] = "\n".join(opportunities)

        return project