from radar.collector import Collector
from radar.enricher import Enricher
from radar.scorer import TrendScorer
from radar.opportunity import OpportunityFinder  # Новый импорт
from radar.analyzer import ProjectAnalyzer
from radar.video_creator import VideoCreator
from radar.config import VIDEOS_PER_RUN

class Pipeline:
    """Главный конвейер RADAR."""

    def __init__(self):
        self.collector = Collector()
        self.enricher = Enricher()
        self.scorer = TrendScorer()
        self.opportunity = OpportunityFinder()  # Инициализация
        self.analyzer = ProjectAnalyzer()
        self.video_creator = VideoCreator()

    def run(self, limit: int = VIDEOS_PER_RUN):
        print("=" * 50)
        print("🛰️ RADAR PIPELINE")
        print("=" * 50)

        # 1. Сбор данных
        projects = self.collector.get_projects()
        print(f"\n[1] Собрано репозиториев: {len(projects)}")

        # 2. Обогащение данных
        enriched_raw = self.enricher.enrich_many(projects)
        print(f"[2] Обогащено: {len(enriched_raw)}")

        # 3. Скоринг и Коммерческий анализ
        print("\n[3] Анализ потенциала и коммерческих возможностей...")
        processed_projects = []
        for project in enriched_raw:
            project = self.scorer.score(project)          # Считаем баллы
            project = self.opportunity.enrich(project)    # Генерируем коммерческий контекст
            processed_projects.append(project)
        
        # Сортируем репозитории по рейтингу
        processed_projects.sort(key=lambda p: p["trend_score"], reverse=True)
        print("    Анализ завершен, проекты отсортированы.")

        print("\n[4] Генерация контента...")

        # Берем топ лучших по лимиту
        for project in processed_projects[:limit]:
            print(f"\n🚀 {project['name']} (TrendScore: {project['trend_score']}/100)")
            
            self.analyzer.analyze_project(project)

            try:
                self.video_creator.create_shorts(project)
            except Exception as e:
                print(f"⚠️ Ошибка при создании видео для {project['name']}: {e}")

        print("\n✅ Pipeline завершён.")