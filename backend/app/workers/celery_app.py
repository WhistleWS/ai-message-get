class CeleryApp:
    def task(self, fn):
        fn.delay = fn
        return fn


celery_app = CeleryApp()
