import urllib.robotparser
parser = urllib.robotparser.RobotFileParser()
parser.set_url("https://books.toscrape.com/robots.txt")
parser.read()
allowed=parser.can_fetch("*", "https://books.toscrape.com/")
print(allowed)