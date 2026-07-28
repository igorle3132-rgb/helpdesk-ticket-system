from src.web import create_app

app = create_app(environment="development")


if __name__ == "__main__":
    app.run()
