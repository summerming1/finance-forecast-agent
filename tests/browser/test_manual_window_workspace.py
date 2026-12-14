"""Real local worker, approved synthetic fixture, and the mounted Streamlit component."""

import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from urllib.request import urlopen
from zipfile import ZipFile

import pytest

pytestmark = pytest.mark.skipif(os.getenv("FFA_BROWSER_E2E") != "1", reason="local browser opt-in")


def test_manual_research_approved_input_to_verified_report(tmp_path):
    from playwright.sync_api import expect, sync_playwright

    repo = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(repo / "tests"))
    from test_focused_pr5_delivery import _write_chart

    out = Path(os.getenv("FFA_MANUAL_OUTPUT", tmp_path / "screens"))
    out.mkdir(parents=True, exist_ok=True)
    raw, source = tmp_path / "simulation.json", tmp_path / "source.json"
    _write_chart(raw, 1200)
    source.write_text(json.dumps({"provenance_type": "simulation_only", "provider": "simulation_only"}))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    env = {
        **os.environ,
        "FFA_WORKSPACE_STATE_DB": str(tmp_path / "isolated.db"),
        "FFA_WORKSPACE_PROJECT_DIR": str(tmp_path / "project"),
        "STREAMLIT_BROWSER_GATHER_USAGE_STATS": "false",
    }
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "apps/streamlit_app.py",
            "--server.headless=true",
            "--server.address=127.0.0.1",
            f"--server.port={port}",
        ],
        cwd=repo,
        env=env,
    )
    try:
        for _ in range(150):
            try:
                with urlopen(base + "/_stcore/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(0.2)
        with sync_playwright() as driver:
            browser = driver.chromium.launch(executable_path=os.getenv("FFA_TEST_CHROMIUM") or None)
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.set_default_timeout(18000)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(base)
            frame = page.frame_locator('iframe[title*="agent_workspace"]')

            def act(name):
                frame.locator(f'[data-action="{name}"]:visible').first.click()

            def ready():
                expect(frame.locator(".busy-bar")).to_have_count(0, timeout=60000)

            def screens(key):
                for w in (1440, 1280, 700, 390):
                    page.set_viewport_size({"width": w, "height": 844 if w == 390 else 900})
                    page.mouse.move(1, 1)
                    page.wait_for_timeout(450)
                    page.screenshot(path=out / f"{key}_{w}.png")
                    assert frame.locator("body").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
                page.set_viewport_size({"width": 1440, "height": 900})

            def check_export(cid, window):
                act("export")
                with page.expect_download(timeout=45000) as download:
                    act("confirm-export")
                dest = out / f"verified_{window}.zip"
                download.value.save_as(dest)
                with ZipFile(dest) as z:
                    recorded = json.loads(z.read("campaign.json"))
                    assert recorded["campaign"]["campaign_id"] == cid
                    assert recorded["campaign"]["research_options"]["manual_experiment"]["sessions"] == window
                    assert recorded["fit_calls"] == 16
                    assert recorded["resource_usage"]["provider"]["http_requests"] == 0
                    report = z.read("REPORT.html").decode()
                    assert "用户选窗口" in report and "相对 MAE 改善" in report
                    assert "不可比较。" not in report

            try:
                expect(frame.locator(".brand-name")).to_be_visible(timeout=30000)
                act("manual-open")
                act("manual-example")
                expect(frame.locator("#manual-data_consent")).not_to_be_checked()
                frame.locator('[name="manual-sessions"][value="504"]').check()
                frame.locator("#manual-data_consent").check()
                act("manual-preview")
                expect(frame.locator('[data-testid="manual-confirmation"]')).to_contain_text("合成示例", timeout=30000)
                act("close-modal")
                ids = []
                for window in (504, 756):
                    act("manual-open")
                    for key, value in (
                        ("project_dir", tmp_path / "project"),
                        ("raw_path", raw),
                        ("source_metadata", source),
                    ):
                        frame.locator("#manual-" + key).fill(str(value))
                    frame.locator("#manual-data_consent").check()
                    frame.locator('[name="manual-sessions"][value="504"]').check()
                    act("manual-preview")
                    preview = frame.locator('[data-testid="manual-confirmation"]')
                    expect(preview).to_contain_text("最近 504", timeout=30000)
                    if window == 756:
                        act("manual-back")
                        frame.locator('[name="manual-sessions"][value="756"]').check()
                        act("manual-preview")
                        expect(preview).to_contain_text("最近 756", timeout=30000)
                    else:
                        screens("preview")
                    act("confirm-create")
                    page.wait_for_url(
                        lambda url: parse_qs(urlparse(str(url)).query).get("campaign", [""])[0] not in ["", *ids],
                        timeout=40000,
                    )
                    cid = parse_qs(urlparse(page.url).query)["campaign"][0]
                    ids.append(cid)
                    result = frame.locator('[data-testid="manual-result"]')
                    active = result.locator(f'.manual-log[data-campaign="{cid}"][aria-current="true"]')
                    expect(active).to_be_visible(timeout=40000)
                    expect(frame.locator(".workspace-header .badge").filter(has_text="已完成")).to_be_visible(
                        timeout=120000
                    )
                    expect(result.locator('[data-action="manual-fold"]')).to_have_count(4, timeout=60000)
                    ready()
                    expect(frame.locator('[data-action="cancel"]')).to_have_count(0)
                    expect(frame.locator(".selected-chip")).to_have_count(0)
                    fold = frame.locator('[data-action="manual-fold"][data-fold="2"]')
                    expect(fold).to_be_enabled()
                    fold.focus()
                    page.keyboard.press("Enter")
                    expect(fold).to_have_attribute("aria-pressed", "true")
                    if window == 756:
                        screens("result")
                    frame.locator('[data-action="manual-table"][data-table="true"]').click()
                    expect(frame.locator(".fold-list")).to_be_visible()
                    check_export(cid, window)
                frame.locator(f'.manual-log[data-campaign="{ids[0]}"]').click()
                page.wait_for_url(lambda url: ids[0] in str(url))
                expect(frame.locator(f'.manual-log[data-campaign="{ids[0]}"][aria-current="true"]')).to_be_visible()
                ready()
                check_export(ids[0], 504)
                page.reload()
                expect(frame.locator('[data-testid="manual-result"]')).to_be_visible(timeout=45000)
                frame.locator('[data-drawer="judgment"]').first.click()
                expect(frame.locator(".drawer").first).to_be_visible()
                page.screenshot(path=out / "evidence.png")
                assert not errors
            except Exception:
                page.screenshot(path=out / "failure.png")
                print(frame.locator("body").inner_text()[:1600], errors)
                raise
            finally:
                browser.close()
    finally:
        process.terminate()
        process.wait(timeout=15)
