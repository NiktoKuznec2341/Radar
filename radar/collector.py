import json
from datetime import datetime, timezone

import requests

from radar.config import (
    GITHUB_API,
    SEARCH_QUERY,
    PER_PAGE,
    REQUEST_TIMEOUT,
    PROJECTS_FILE,
    MIN_STARS,
    MAX_DAYS_WITHOUT_UPDATE,
    ALLOWED_LANGUAGES,
    JSON_INDENT,
)

from radar.models import Project


class Collector:

    def __init__(self):

        self.stats = {
            "received": 0,
            "forks": 0,
            "stars": 0,
            "description": 0,
            "language": 0,
            "inactive": 0,
            "accepted": 0,
        }

    def get_projects(self):

        params = {
            "q": SEARCH_QUERY,
            "sort": "updated",
            "order": "desc",
            "per_page": PER_PAGE,
        }

        response = requests.get(
            GITHUB_API,
            params=params,
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        data = response.json()

        self.stats["received"] = len(data["items"])

        projects = []

        for repo in data["items"]:

            if not self._filter(repo):
                continue

            projects.append(
                Project(
                    name=repo["name"],
                    owner=repo["owner"]["login"],
                    url=repo["html_url"],
                    stars=repo["stargazers_count"],
                    language=repo["language"],
                    description=repo["description"],
                )
            )

        self.stats["accepted"] = len(projects)

        self.save(projects)

        self.print_statistics()

        return projects

    def _filter(self, repo):

        if repo["fork"]:
            self.stats["forks"] += 1
            return False

        if repo["stargazers_count"] < MIN_STARS:
            self.stats["stars"] += 1
            return False

        if not repo["description"]:
            self.stats["description"] += 1
            return False

        if repo["language"] not in ALLOWED_LANGUAGES:
            self.stats["language"] += 1
            return False

        updated = datetime.fromisoformat(
            repo["updated_at"].replace("Z", "+00:00")
        )

        days = (
            datetime.now(timezone.utc) - updated
        ).days

        if days > MAX_DAYS_WITHOUT_UPDATE:
            self.stats["inactive"] += 1
            return False

        return True

    def save(self, projects):

        data = [
            project.__dict__
            for project in projects
        ]

        with open(PROJECTS_FILE, "w", encoding="utf-8") as file:

            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=JSON_INDENT,
            )

    def print_statistics(self):

        print("\n========== COLLECTOR REPORT ==========\n")

        print(f"Получено          : {self.stats['received']}")
        print(f"Fork              : {self.stats['forks']}")
        print(f"Мало звезд        : {self.stats['stars']}")
        print(f"Нет описания      : {self.stats['description']}")
        print(f"Язык не подходит  : {self.stats['language']}")
        print(f"Неактивен давно   : {self.stats['inactive']}")
        print(f"Прошло фильтр     : {self.stats['accepted']}")

        print("\n======================================\n")