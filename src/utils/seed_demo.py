from src.services.demo_store import DemoStore

if __name__ == '__main__':
    demo = DemoStore()
    print({'flights': len(demo.flights), 'passengers': len(demo.passengers), 'crew': len(demo.crew), 'assets': len(demo.assets)})
