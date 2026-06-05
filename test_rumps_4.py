import rumps
class TestApp(rumps.App):
    def __init__(self):
        super(TestApp, self).__init__("App Name", title="🌀")
        self.mode = "title"

    @rumps.timer(2)
    def update(self, _):
        if self.mode == "title":
            self.icon = "up1down1.png"
            self.title = None
            self.mode = "icon"
            print("Set to icon mode")
        else:
            self.icon = None
            self.title = "🌀"
            self.mode = "title"
            print("Set to title mode")

if __name__ == "__main__":
    TestApp().run()
