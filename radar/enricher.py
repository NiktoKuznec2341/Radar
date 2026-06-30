import requests

class Enricher:
    """Модуль для обогащения данных о репозиториях через GitHub API"""
    def __init__(self):
        self.session = requests.Session()

    def enrich_many(self, projects: list) -> list:
        """Обогащает список проектов расширенными метаданными"""
        enriched = []
        for project in projects:
            enriched_project = self.enrich(project)
            if enriched_project:
                enriched.append(enriched_project)
        return enriched

    def enrich(self, project: dict) -> dict:
        """Делает запрос к GitHub API для получения детальной информации о репозитории"""
        owner = project.get("owner")
        name = project.get("name")
        
        if not owner or not name:
            return None
            
        url = f"https://api.github.com/repos/{owner}/{name}"

        try:
            # Запрашиваем расширенные данные у GitHub
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            data = response.json()
        except Exception:
            # Если запрос упал (например, из-за лимитов GitHub API), 
            # пропускаем проект, чтобы конвейер не падал
            return None

        # Формируем полный коммерческий профиль проекта
        return {
            "name": project["name"],
            "owner": project["owner"],
            "url": project["url"],
            "stars": project["stars"],
            "language": project["language"],
            "description": data.get("description") or project.get("description", ""),
            "homepage": data.get("homepage"),
            "topics": data.get("topics", []),
            "license": (
                data.get("license", {}).get("spdx_id")
                if data.get("license")
                else None
            ),
            "updated": data.get("updated_at"),
            "created": data.get("created_at"),
        }