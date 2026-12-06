"""Run against a booted iPad simulator with safaridriver -p 4444."""
import argparse
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.request import Request, urlopen

PAGE = Path(__file__).resolve().parents[1] / "index.html"


class TimerPage(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(PAGE.read_bytes())


def request(url, data=None, method="POST"):
    body = json.dumps(data).encode() if data is not None else None
    req = Request(url, body, {"Content-Type": "application/json"}, method=method)
    with urlopen(req, timeout=40) as response:
        return json.load(response)["value"]


def verify(session):
    def js(script, *args):
        return request(session + "/execute/sync", {"script": script, "args": args})

    def click(selector):
        js("""
            const button = document.querySelector(arguments[0]);
            if (!button || button.disabled || !button.getClientRects().length) throw Error(arguments[0]);
            button.click();
        """, selector)

    def fill(selector, value):
        js("""
            const input = document.querySelector(arguments[0]);
            input.value = arguments[1];
            input.dispatchEvent(new Event('input', {bubbles: true}));
        """, selector, value)

    def check(**expected):
        actual = js("return Object.fromEntries(arguments[0].map(id => [id, document.getElementById(id).textContent]))", list(expected))
        assert actual == expected, (actual, expected)

    def reload():
        request(session + "/refresh", {})

    def advance(minutes):
        js("const g = JSON.parse(localStorage.getItem('MET3Group.v1')); Date.now = () => g.start + arguments[0] * 60000;", minutes)
        js("window.dispatchEvent(new Event('pageshow'));")

    save = "#config button.primary"
    first = "#parts .part:first-child"
    last = "#parts .part:last-child"
    check(course="MET3", phase="Presentasjon", time="10")
    click("#start")
    advance(9)
    check(time="1:00", notice="")
    assert js("return document.body.classList.contains('final-minute')")
    click("#question")
    check(phase="Spørsmålsrunde", time="21")
    click("#pause")
    reload()
    check(phase="Spørsmålsrunde", time="21", notice="Eksamen er satt på pause")

    click("#settings")
    fill("#examName", "BIO101")
    fill("#examSubtitle", "Praktisk prøve")
    fill("#total", "40")
    fill(first + " input[type=text]", "Forberedelse")
    fill(first + " input[type=number]", "5")
    fill(last + " input[type=text]", "Forsøk")
    click("#addPart")
    fill("#parts .part:nth-child(2) input[type=number]", "15")
    fill(last + " input[type=text]", "Samtale")
    fill("#total", "20")
    click(save)
    assert js("return document.querySelector('#panel').open && !document.querySelector('#config').checkValidity()")
    fill("#total", "40")
    click("#config summary")
    fill("#secondsWindow", "3")
    click("#tint")
    click(save)
    check(course="MET3", phase="Spørsmålsrunde", time="21")
    advance(9)
    click("#pause")
    advance(30)
    check(phase="Tiden er ute")
    click("#next")
    reload()
    check(course="BIO101", subtitle="Praktisk prøve", phase="Forberedelse", schedule="Forberedelse 5 min · Forsøk 15 min · Samtale 20 min")
    assert js("return document.title") == "BIO101 · Eksamenstimer"
    click("#start")
    advance(2)
    check(time="3:00")
    advance(4)
    assert not js("return document.body.classList.contains('final-minute')")
    click("#question")
    check(phase="Forsøk", time="16", examLeft="36 min igjen av eksamen")
    advance(20)
    check(phase="Samtale", time="20")
    advance(40)
    check(phase="Tiden er ute", time="+0:00")
    click("#next")

    click("#start")
    js("""
        const start = JSON.parse(localStorage.getItem('MET3Group.v1')).start;
        Date.now = () => start + 5 * 60000;
        document.querySelector('#question').click();
    """)
    check(phase="Forsøk", time="15")
    advance(40)
    click("#next")

    click("#settings")
    click(first + " button")
    click(first + " button")
    fill(last + " input[type=text]", "Skriftlig eksamen")
    fill("#examSubtitle", "")
    click(save)
    reload()
    check(subtitle="", phase="Skriftlig eksamen", time="40")
    click("#start")
    assert js("return document.querySelector('#question').hidden && document.querySelector('#subtitle').hidden")
    advance(40)
    click("#next")
    click("#settings")
    click("#met3")
    click(save)
    reload()
    check(course="MET3", phase="Presentasjon", time="10")

    js("""
        localStorage.removeItem('ExamSetup.v1');
        localStorage.setItem('TimerDuration','25');
        localStorage.setItem('MET3Presentation','7');
        const start = Date.now() - 8 * 60000;
        localStorage.setItem('MET3Group.v1', JSON.stringify({
            total: 25, presentation: 7, start, pause: start + 8 * 60000, handover: 6 * 60000
        }));
    """)
    reload()
    check(phase="Spørsmålsrunde", time="17", notice="Eksamen er satt på pause")
    advance(8)
    click("#pause")
    advance(25)
    click("#next")
    check(phase="Presentasjon", time="7", examLeft="25 min igjen av eksamen")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--driver", default="http://127.0.0.1:4444")
    parser.add_argument("--udid", help="Select a specific iPad simulator")
    args = parser.parse_args()
    capabilities = {"browserName": "Safari", "platformName": "iOS", "safari:deviceType": "iPad", "safari:useSimulator": True}
    if args.udid:
        capabilities["safari:deviceUDID"] = args.udid
    with HTTPServer(("127.0.0.1", 0), TimerPage) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        result = request(args.driver + "/session", {"capabilities": {"alwaysMatch": capabilities}})
        session = args.driver + "/session/" + result["sessionId"]
        try:
            request(session + "/url", {"url": f"http://127.0.0.1:{server.server_port}/"})
            verify(session)
            print("Passed iPad Safari exam setup and timing checks")
        finally:
            request(session, method="DELETE")
            server.shutdown()


if __name__ == "__main__":
    main()
