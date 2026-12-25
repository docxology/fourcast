"""Optional end-to-end check of an installed FourCast package with Chromium."""

from base64 import b64encode
from io import BytesIO
from pathlib import Path
import argparse
from hashlib import sha256
import json
import os
import threading
import time
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright, expect

from fourcast.server import Server
from fourcast.console import Console
from fourcast.rehearsal import Rehearsal


def busy_response(message):
    return (
        message.type == "error"
        and "the server responded with a status of 429" in message.text
    )


def exercise(b, url, screenshot=None):
    page = b.new_page(viewport={"width": 1480, "height": 1060}, accept_downloads=True)
    errors = []
    page_errors = []
    page.on("pageerror", lambda err: page_errors.append(str(err)))
    page.on(
        "console",
        lambda msg: errors.append(msg.text)
        if msg.type == "error" and not busy_response(msg)
        else None,
    )
    page.set_default_timeout(8500)
    page.goto(url)
    expect(page).to_have_title("FourCast · OBS")
    locate = page.locator

    def click(selector):
        locate(selector).click()

    def button(label):
        page.get_by_role("button", name=label, exact=True).click()

    def download(label):
        with page.expect_download() as info:
            button(label)
        return Path(info.value.path()).read_bytes()

    expect(locate("#program img")).to_be_visible()
    assert "#" not in page.url
    click("#bundles")
    button("ReviewStream · Year in review")
    button("Load rundown")
    expect(locate("#showTitle")).to_have_text("ReviewStream · Year in review")
    locate(".cueRow").nth(1).click()
    click("#cueSegment")
    expect(locate("#preview .sceneName")).to_have_text("Slides")
    click("#startClock")
    click("#goTimer")
    page.mouse.move(0, 0)
    expect(locate("#toast")).to_be_hidden(timeout=6500)
    expect(locate("#preview img")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    if screenshot:
        page.screenshot(path=screenshot, full_page=True)
    click("#checkShow")
    expect(locate("#body")).to_contain_text("8 segments bound")
    click("#close")
    click("#defer")
    expect(locate("#summary")).to_have_text("0/8 done · 1 deferred")
    click("#done")
    click("#report")
    progress = json.loads(download("Export progress"))
    assert progress["segments"][1]["status"] == "done"
    click("#close")
    click("#mark")
    click("#notes")
    locate("#body input[type=text]").fill("Confidential test note")
    button("Add note")
    chapter = download("Chapter text").decode()
    log = json.loads(download("Export log"))
    assert (
        "Confidential" not in chapter
        and "Short reviews" in chapter
        and len(log["entries"]) == 2
        and log["entries"][1]["text"].startswith("Confidential")
    )
    click("#close")
    click("#cut")
    expect(locate("#program .sceneName")).to_have_text("Slides")
    click("#fade")
    expect(locate("#program .sceneName")).to_have_text("Opening")
    print("PASS clock, log, chapter text, cue, cut, fade")
    click(".channel:first-child button")
    expect(locate(".channel:first-child button.muted")).to_be_visible()
    locate(".source button[aria-label^='Crop ']:enabled").first.click()
    locate(".coords input").first.fill("12")
    button("Apply to Preview")
    page.wait_for_timeout(950)
    locate(".source button[aria-label^='Crop ']:enabled").first.click()
    expect(locate(".coords input").first).to_have_value("12")
    click("#close")
    click("#settings")
    page.get_by_text("Automatic scene snapshots", exact=True).click()
    click("#close")
    expect(locate("#preview img")).to_be_hidden()
    click("#framesInfo")
    expect(locate("#preview img")).to_be_visible()
    page.wait_for_timeout(1500)
    expect(locate("#preview img")).to_be_visible()
    click("#settings")
    page.get_by_text("Automatic scene snapshots", exact=True).click()
    click("#close")
    page.reload()
    expect(locate(".cueRow").nth(1)).to_have_attribute("aria-current", "true")
    expect(locate("#summary")).to_have_text("1/8 done · 0 deferred")
    click("#bundles")
    data = download("Export bundle")
    result = json.loads(data)
    binding = json.loads(download("Save local bindings"))
    assert binding["sha256"] == sha256(data).hexdigest()
    assert binding["scenes"][1] == "Slides" and "scenes" not in result
    assert result["segments"][0]["role"] == "Shot 1" and b"Confidential" not in data
    locate("#body input[type=file]").set_input_files(
        {"name": "test.json", "mimeType": "application/json", "buffer": data}
    )
    expect(locate("#body .binding select").first).to_be_visible()
    for i, sel in enumerate(locate("#body .binding select").all()):
        sel.select_option(index=i + 1)
    button("Load rundown")
    expect(locate("#dialog")).to_be_hidden()
    page.reload()
    expect(locate("#notes")).to_have_text("Log (2)")
    expect(locate("#showTitle")).to_have_text("ReviewStream · Year in review")
    # Output confirmations here run against the in-memory adapter.
    click("#outputs")
    button("Start recording")
    button("Cancel")
    expect(locate("#record")).to_have_text("Record idle")
    click("#outputs")
    button("Start recording")
    button("Start recording")
    expect(locate("#record.active")).to_be_visible()
    click("#outputs")
    button("Stop recording")
    button("Stop recording")
    expect(locate("#record")).to_have_text("Record idle")
    print("PASS simulated recording cancel, start and stop")
    # All these local tools must remain independent of the action channel.
    writes = []
    page.on(
        "request",
        lambda req: writes.append("action") if req.url.endswith("/action") else None,
    )
    click("#activity")
    expect(locate("#body")).to_contain_text("start record")
    click("#close")
    page.keyboard.press("Control+k")
    locate(".quickList").get_by_text("Audience questions").click()
    # Force the list to scroll so that pinning must bring its new first row back.
    locate("#queue").evaluate("q => q.style.maxHeight = '98px'")
    locate("#questionText").fill("Question one")
    locate("#questionText").press("Enter")
    locate("#questionText").fill("Question two")
    click("#addQuestion")
    assert locate("#queue").evaluate("q => q.scrollTop > 0")
    locate(".question").nth(1).get_by_text("Pin", exact=True).click()
    expect(locate(".question").first).to_contain_text("Question two")
    expect(locate(".question").first.get_by_text("Unpin", exact=True)).to_be_focused()
    assert locate("#queue").evaluate("q => q.scrollTop <= 1")
    locate("#queue").evaluate("q => q.style.removeProperty('max-height')")
    locate(".question").first.get_by_text("Answered", exact=True).click()
    click("#answeredQuestions")
    button("Reopen")
    click("#openQuestions")
    click("#chatLink")
    locate("#body input").fill("https://youtu.be/aBc01De_2-3?source=ignored")
    expect(locate("#body a").last).to_have_attribute(
        "href", "https://www.youtube.com/live_chat?v=aBc01De_2-3"
    )
    button("Save in this tab")
    click("#settings")
    button("Interview")
    expect(locate(".modules section").first).to_have_id("mixerPanel")
    expect(locate("#sourcePanel")).to_be_hidden()
    layout = download("Export layout")
    assert set(json.loads(layout)) == {"version", "order", "visible", "health"}
    button("Studio")
    field = locate("#body input[type=file]")
    field.set_input_files(
        {
            "name": "invalid.json",
            "mimeType": "application/json",
            "buffer": b'{"version":1,"keys":true}',
        }
    )
    expect(locate("#body .warning")).to_contain_text("layout file")
    expect(locate("#sourcePanel")).to_be_visible()
    field.set_input_files(
        {"name": "layout.json", "mimeType": "application/json", "buffer": layout}
    )
    expect(locate("#sourcePanel")).to_be_hidden()
    click("#close")
    click("#agendaTab")
    click("#goTimer")
    page.wait_for_timeout(1250)
    click("#goTimer")
    frozen = locate("#timer").inner_text()
    click("#checkShow")
    locate(".manualChecks input[type=checkbox]").first.check()
    locate(".manualChecks input[type=text]").fill("Check credits")
    button("Add")
    expect(locate(".manualChecks")).to_contain_text("1/5")
    click("#close")
    page.reload()
    expect(locate("#program img")).to_be_visible()
    expect(locate("#timer")).to_have_text(frozen)
    expect(locate("#goTimer")).to_have_text("Resume")
    expect(locate("#sourcePanel")).to_be_hidden()
    click("#checkShow")
    expect(locate(".manualChecks")).to_contain_text("0/5")
    click("#close")
    click("#questionsTab")
    export = download("Export")
    assert len(json.loads(export)["questions"]) == 2 and b"Confidential" not in export
    click("#agendaTab")
    click("#settings")
    button("Studio")
    click("#close")
    click("#notes")
    button("Pause clock")
    locate(".logEntry[data-kind=chapter]").get_by_text("Edit", exact=True).click()
    expect(page.get_by_role("button", name="Export log")).to_be_disabled()
    locate(".logEdit input").first.fill("02:13")
    button("Save changes")
    button("Preview chapters")
    page.get_by_label("Recording offset in seconds").fill("-160")
    expect(page.get_by_role("button", name="Chapter text")).to_be_disabled()
    page.get_by_label("Recording offset in seconds").fill("-13")
    adjusted = download("Chapter text")
    assert adjusted.startswith(b"00:02:00 ") and b"Confidential" not in adjusted
    button("Use original times")
    locate("#body input[type=search]").fill("Confidential")
    button("Remove")
    button("Undo removal")
    button("Resume clock")
    log = json.loads(download("Export log"))
    assert len(log["entries"]) == 2 and log["entries"][0]["seconds"] == 133
    click("#close")
    click("#bundles")
    button("Guest interview")
    button("Load rundown")
    click("#questionsTab")
    expect(locate(".question")).to_have_count(0)
    assert len(json.loads(download("Export previous queue"))["questions"]) == 2
    click("#chatLink")
    expect(locate("#body input")).to_have_value("")
    click("#close")
    click("#agendaTab")
    # Seeded DOM exercise. Assert selection, statuses and progress after every event.
    assert page.evaluate("""() => {
      let seed=0x4ca57,position=0;
      const random=n=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return Math.floor(n*seed/4294967296)};
      const rows=()=>[...document.querySelectorAll('.cueRow')];
      const status=rows().map(()=>0);
      for(let i=0;i<256;i++){
        const op=random(5);
        if(op===0){
          position=random(status.length);
          rows()[position].click();
        } else if(op===1) {
          position=Math.min(position+1,status.length-1);
          document.getElementById('nextSegment').click();
        } else if(op===2 || op===3) {
          const f=op===2?1:2;
          status[position]=status[position]===f?0:f;
          document.getElementById(f===1?'done':'defer').click();
        } else document.getElementById('resetTimer').click();
        const counts=v=>status.filter(x=>x===v).length;
        const summary=counts(1)+'/'+status.length+' done · '+counts(2)+' deferred';
        if(document.getElementById('summary').textContent!==summary ||
           !rows()[position].matches('[aria-current=true]')) return false;
      }
      return true;
    }""")
    assert not writes
    print(
        "PASS layouts, manual checks, queue isolation, chapter correction, timer reload, 256 local actions without OBS writes"
    )
    for width in [1536, 1280, 1100, 1051, 1024, 790, 761, 760, 390, 350, 320]:
        page.set_viewport_size({"width": width, "height": 844})
        page.wait_for_timeout(250)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (
            width,
            page.evaluate("document.documentElement.scrollWidth"),
        )
    assert not errors, errors[:3]
    # Keep local notes available across repeated bridge failures.
    page.route("**/state", lambda route: route.abort())
    expect(locate("#mode")).to_have_text("Disconnected")
    click("#notes")
    page.wait_for_timeout(2600)
    expect(locate("#dialog")).to_be_visible()
    assert json.loads(download("Export log")) == log
    assert not page_errors, page_errors[:3]
    print(
        "PASS mixer, crop readback, portable bundle round trip, same-tab reload, narrow widths, offline log access"
    )
    page.close()


def resume_cue(browser, url, mobile=None, sound=None):
    """A local intention may never cue, switch or acknowledge an OBS action."""
    page = browser.new_page(viewport={"width": 1360, "height": 960})
    errors, writes = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: writes.append(r.method) if r.url.endswith("/action") else None)
    page.set_default_timeout(8500)
    page.add_init_script("""
    {
      const native=window.fetch.bind(window), now=performance.now.bind(performance);
      window.shift=0;
      performance.now=()=>now()+window.shift;
      window.fetch=async (path,options)=>{
        const r=await native(path,options);
        if(path==='/state' && window.hold) {
          document.documentElement.dataset.wait='yes';
          await new Promise(resolve=>{window.release=resolve;});
        }
        if(path==='/state' && window.paused){
          const sample=await r.json();
          return new Response(JSON.stringify({...sample,record:true,paused:true,guard:"sim-paused"}));
        }
        return r;
      };
    }
    """)
    page.goto(url)
    loc = page.locator
    loc("#bundles").click()
    page.get_by_role("button", name="SynthOBS · Solar wind").click()
    page.get_by_role("button", name="Load rundown").click()
    loc(".cueRow").nth(2).click()
    loc("#startClock").click()
    loc("#goTimer").click()
    loc("#pinCue").click()
    expect(loc("#timer")).to_have_text("02:59")
    loc(".cueRow").nth(3).click()
    expect(loc("#cueIndex")).to_have_text("Pinned 03")
    expect(loc("#cueDetail")).to_have_text("Selected 04")
    expect(loc("#cueWindow")).to_have_text("00:05:00 – 00:08:00")
    loc("#questionsTab").click()
    expect(loc("#agendaKeys")).to_be_hidden()
    page.reload()
    expect(loc("#cueIndex")).to_have_text("Pinned 03")
    loc("#questionsTab").click()
    for width in (1024, 768, 320, 390):
        page.set_viewport_size({"width": width, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), width
    if mobile:
        expect(loc("#preview img")).to_be_visible()
        expect(loc("#program img")).to_be_visible()
        page.evaluate("scrollTo(0,0)")
        page.screenshot(path=mobile, full_page=True)
    loc("#returnCue").click()
    expect(loc("#agenda")).to_be_visible()
    expect(loc("#segment")).to_have_value("2")
    expect(loc("#goTimer")).to_have_text("Resume")
    expect(loc("#timer")).not_to_have_text("03:00")
    loc("#done").click()
    expect(loc("#pinCue")).to_be_disabled()
    expect(loc("#pinCue")).to_have_attribute("aria-pressed","false")
    loc("#report").click()
    page.get_by_role("button", name="Select scheduled cue 1", exact=True).click()
    expect(loc("#segment")).to_have_value("0")
    loc("#pinCue").click()
    loc("#defer").click()
    expect(loc("#pinCue")).to_have_attribute("aria-pressed","false")
    loc("#routing").click()
    hold_a = page.get_by_role("button", name="Hold A", exact=True)
    hold_b = page.get_by_role("button", name="Hold B", exact=True)
    hold_a.click()
    value_a = loc(".passRow").first.locator("span").nth(1)
    expect(value_a).to_contain_text("/")
    first_pass = value_a.inner_text()
    hold_b.click()
    expect(value_a).to_have_text(first_pass)
    expect(loc(".passRow").first.locator("span").last).to_contain_text("/")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.set_viewport_size({"width": 1200, "height": 760})
    if sound:
        page.mouse.move(0,0)
        expect(hold_a).to_be_enabled()
        expect(loc("#toast")).to_be_hidden()
        page.screenshot(path=sound)
    page.get_by_role("button", name="Clear passes", exact=True).click()
    expect(value_a).to_have_text("—")
    hold_a.click()
    loc("#close").click()
    loc("#routing").click()
    expect(value_a).to_have_text("—")
    loc("#close").click()
    loc("#checkShow").click()
    expect(loc("#observedChecks")).to_contain_text("Last sample requested")
    page.evaluate("window.hold=true")
    expect(loc("html")).to_have_attribute("data-wait","yes")
    page.evaluate("window.shift=4800")
    expect(loc("#observedChecks")).to_contain_text("State expired")
    expect(loc("#observedChecks")).not_to_contain_text("Recording")
    expect(loc("#cueMatch")).to_have_text("Recheck state")
    page.evaluate("window.shift=0; window.hold=false; window.paused=true; window.release()")
    expect(loc("#observedChecks")).to_contain_text("Paused",timeout=7500)
    assert not errors and not writes, (errors, writes)
    print("PASS cue pin, paused return, reload, scheduled jump, A/B audio holds, stale and updated preflight without actions")
    page.close()


def interruptions(browser, url):
    """Delay real responses at the browser boundary of a simulated desk."""
    page = browser.new_page(viewport={"width": 790, "height": 844})
    errors = []
    writes = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on(
        "request",
        lambda r: writes.append("action") if r.url.endswith("/action") else None,
    )
    page.set_default_timeout(9000)
    page.add_init_script("""
    {
      const nativeFetch=window.fetch.bind(window);
      const now=performance.now.bind(performance);
      window.shift=0;
      performance.now=()=>now()+window.shift;
      window.delaySnapshots=true;
      window.fetch=async (path,options)=>{
        const r=await nativeFetch(path,options);
        if(path==='/launch'){
          document.documentElement.dataset.launch="waiting";
          await new Promise(resolve=>{window.resumeLaunch=resolve;});
          delete document.documentElement.dataset.launch;
          return new Response(JSON.stringify({bundle:{version:1,title:'Delayed',segments:[
            {label:'Remote panel',role:'Unmapped',minutes:3}
          ]}}));
        }
        if(path==='/snapshot' && JSON.parse(options.body).which==='preview' && window.delaySnapshots){
          document.documentElement.dataset.preview="waiting";
          await new Promise(resolve=>{window.resumePreview=resolve;});
        }
        return r;
      };
    }
    """)
    page.goto(url)
    expect(page.locator("html")).to_have_attribute("data-launch", "waiting")
    # Pinning also counts as work, even when no row or status has changed.
    page.locator("#pinCue").click()
    page.evaluate("window.resumeLaunch()")
    expect(page.locator("#toast")).to_contain_text("Kept the active rundown")
    expect(page.locator("#cueIndex")).to_have_text("Pinned 01")
    page.locator("#pinCue").click()
    page.evaluate("sessionStorage.removeItem('launchPending')")
    page.reload()
    expect(page.locator("html")).to_have_attribute("data-launch", "waiting")
    # Reset alone counts as work, even if the restored plan has the same rows.
    page.locator("#resetTimer").click()
    page.evaluate("window.resumeLaunch()")
    expect(page.locator("#toast")).to_contain_text("Kept the active rundown")
    expect(page.locator("#dialog")).to_be_hidden()
    page.evaluate("sessionStorage.removeItem('launchPending')")
    page.reload()
    expect(page.locator("html")).to_have_attribute("data-launch", "waiting")
    expect(page.locator("html")).to_have_attribute("data-preview", "waiting")
    page.locator(".cueRow").nth(1).click()
    page.locator("#goTimer").click()
    page.evaluate("window.resumeLaunch()")
    expect(page.locator("#toast")).to_contain_text("Kept the active rundown")
    expect(page.locator("#goTimer")).to_have_text("Pause")
    expect(page.locator("#dialog")).to_be_hidden()
    # Age the outstanding Preview while a newer state response arrives.
    page.evaluate("window.shift=6000")
    page.wait_for_timeout(1600)
    page.evaluate("window.resumePreview()")
    expect(page.locator("#cut")).to_be_disabled()
    expect(page.locator("#preview img")).to_be_hidden()
    expect(page.locator("#cueSegment")).to_be_enabled()
    page.evaluate("window.delaySnapshots=false;window.resumePreview()")
    expect(page.locator("#preview img")).to_be_visible(timeout=12000)
    expect(page.locator("#cut")).to_be_enabled()
    for attempt in range(2):
        page.locator("#bundles").click()
        page.get_by_role("button", name="Resume launch bundle").click()
        expect(page.locator("html")).to_have_attribute("data-launch", "waiting")
        page.evaluate("window.resumeLaunch()")
        expect(page.locator("#dialogTitle")).to_have_text("Bind scenes")
        if not attempt:
            page.locator("#close").click()
            page.reload()
            expect(page.locator("#program img")).to_be_visible(timeout=10000)
    page.locator(".binding select").first.select_option(index=1)
    page.get_by_role("button", name="Load rundown").click()
    expect(page.locator("#showTitle")).to_have_text("Delayed")
    # Invalid persisted data must not prevent a fresh desk from painting.
    page.evaluate("""() => {for(const k of Object.keys(sessionStorage)){
        if(k.startsWith('["rundown"') || k.startsWith('workspace:') || k.startsWith('layout:'))
          sessionStorage.setItem(k,'{');
    }}""")
    page.reload()
    expect(page.locator("#program img")).to_be_visible(timeout=10000)
    expect(page.locator(".cueRow").first).to_be_visible()
    assert not errors and not writes
    page.close()
    page = browser.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script(
        """Object.defineProperty(window,'sessionStorage',{get(){ throw Error("storage disabled"); }});"""
    )
    page.goto(url)
    expect(page.locator("#storageNotice")).to_be_visible()
    expect(page.locator("#program img")).to_be_visible(timeout=10000)
    page.locator("#startClock").click()
    page.locator("#mark").click()
    expect(page.locator("#notes")).to_have_text("Log (1)")
    assert not errors
    page.close()
    print(
        "PASS late Preview, interrupted launch, resumed bindings, corrupt and unavailable storage"
    )


def solar_show(browser, url, screenshot=None):
    """The same assets feed the offline ZIP and simulated scene monitor."""
    from fourcast.kits import library_zip, solar_kit

    page = browser.new_page(
        viewport={"width": 1480, "height": 1060}, accept_downloads=True,
        device_scale_factor=2 if screenshot else 1,
    )
    page.set_default_timeout(12000)
    errors, external = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda r: external.append(r.method)
            if not r.url.startswith(("http://127.0.0.1:", "blob:", "data:")) else None)
    page.goto(url)
    locate = page.locator
    expect(locate("#program img")).to_be_visible()
    locate("#bundles").click()
    with page.expect_download() as pending:
        page.get_by_role("link", name="Download media kit").click()
    assert Path(pending.value.path()).read_bytes() == solar_kit()
    page.get_by_role("button", name="SynthOBS · Solar wind").click()
    expect(locate(".binding select")).to_have_count(6)
    page.get_by_role("button", name="Load rundown").click()
    expect(locate(".cueRow")).to_have_count(7)
    expect(locate("#program .sceneName")).to_have_text("Opening")
    roles = ["Solar title", "Solar wind", "Gateway", "Discussion", "Solar standby", "Solar wind", "Closing"]
    for i, role in enumerate(roles):
        locate(".cueRow").nth(i).click()
        locate("#cueSegment").click()
        expect(locate("#preview .sceneName")).to_have_text(role)
        expect(locate("#cut")).to_be_enabled()
        assert locate("#scenes").evaluate("""list=>{
          const area=list.getBoundingClientRect(),row=list.querySelector(".pvw").getBoundingClientRect();
          return row.top>=area.top-1 && row.bottom<=area.bottom+1;
        }""")
        if screenshot and i == 2:
            locate("#pinCue").click()
            page.mouse.move(0, 0)
            expect(locate("#toast")).to_be_hidden()
            expect(locate("#preview img")).to_be_visible()
            expect(locate("#program img")).to_be_visible()
            for bus in ("#preview", "#program"):
                locate(bus + " img").evaluate("img => img.decode()")
            expect(locate("#stream")).to_contain_text("offline")
            page.screenshot(path=screenshot)
        locate("#cut").click()
        expect(locate("#program .sceneName")).to_have_text(role)
        locate("#done").click()
    expect(locate("#summary")).to_have_text("7/7 done · 0 deferred")
    page.reload()
    expect(locate("#showTitle")).to_have_text("SynthOBS · Solar wind")
    expect(locate("#summary")).to_have_text("7/7 done · 0 deferred")
    expect(locate("#stream")).to_contain_text("offline")
    assert not errors and not external, (errors, external)
    page.close()
    print("PASS offline SynthOBS kit, seven cues and takes, standby, return and reload")

    page = browser.new_page(accept_downloads=True)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda r: external.append(r.method)
            if not r.url.startswith(("http://127.0.0.1:", "blob:", "data:")) else None)
    page.goto(url)
    locate = page.locator
    expect(locate("#solarStatus")).to_be_hidden()
    locate("#bundles").click()
    page.get_by_label("Search examples").fill("synthobs-current")
    with page.expect_download() as pending:
        locate(".libraryRow a").click()
    assert Path(pending.value.path()).read_bytes() == library_zip("synthobs-current")
    locate(".libraryRow button").click()
    expect(locate(".binding select")).to_have_count(6)
    page.get_by_role("button", name="Load rundown").click()
    for i, role in enumerate(["NOAA · Solar title", "NOAA · Current wind", "NOAA · Gateway",
                              "NOAA · Discussion", "Solar standby", "NOAA · Current wind", "Closing"]):
        locate(".cueRow").nth(i).click()
        locate("#cueSegment").click()
        expect(locate("#preview .sceneName")).to_have_text(role)
        expect(locate("#preview img")).to_be_visible()
    # Supply synthetic state once. Expiry must clear the speed even before another poll.
    page.evaluate("""() => {
      const request=window.fetch.bind(window);
      let first=true;
      window.fetch=async (path,options)=>{
        const reply=await request(path,options);
        if (path!=="/state" || !reply.ok) return reply;
        if (!first) return new Promise(()=>{});
        const data=await reply.json();
        data.solar={status:"current", speed:402.7, observed:"2026-12-15T19:43:00Z", expiresIn:1.5};
        first=false;
        return new Response(JSON.stringify(data),{headers:{"Content-Type":"application/json"}});
      };
    }""")
    expect(locate("#windValue")).to_contain_text("402.7 km/s")
    expect(locate("#windLabel")).to_have_text("HOLD", timeout=3000)
    expect(locate("#windValue")).not_to_contain_text("km/s")
    assert not errors and not external, (errors, external)
    page.close()
    print("PASS current bundle fork, seven replay previews, UTC wind display and expiry")


def review_deck(page, search):
    """Use only the public show pages. Catch writes from both popups as well."""
    search.fill("review-2026")
    expect(page.locator(".libraryRow")).to_have_count(1)
    calls, errors = [], []

    def watch(request):
        if request.url.endswith("/action"):
            calls.append(request.url)

    page.context.on("request", watch)
    with page.expect_popup() as opened:
        page.get_by_role("link", name="Open presenter deck ↗").click()
    deck = opened.value
    deck.set_default_timeout(6500)
    deck.on("pageerror", lambda exc: errors.append(str(exc)))
    find = deck.locator
    expect(find("#count")).to_have_text("0 / 141 reviewed")
    assert "#" not in deck.url and deck.evaluate("!window.opener")
    expect(find("#obsLink")).to_be_hidden()
    find("#pin").click()
    find("#forward").click()
    expect(find("#heading")).to_have_text("Light for a lost ant")
    expect(find("#stepIndex")).to_have_text("1 / 130")
    deck.keyboard.press("j")
    expect(find("#stepIndex")).to_have_text("2 / 130")
    deck.keyboard.press("k")
    expect(find("#stepIndex")).to_have_text("1 / 130")
    find("#works").click()
    expect(find("#stepIndex")).to_have_text("1 / 141")
    find("#show").click()
    expect(find("#stepIndex")).to_have_text("3 / 154")
    find("#back").click()
    expect(find("#stepIndex")).to_have_text("2 / 154")
    find("#returnPin").click()
    expect(find("#stepIndex")).to_have_text("1 / 154")
    expect(find("#count")).to_have_text("0 / 141 reviewed")
    with deck.expect_popup() as popup:
        find("#audience").click()
    audience = popup.value
    expect(audience.locator(".slate")).to_have_css("position", "relative")
    expect(audience.locator("#notes, #edition, button")).to_have_count(0)
    find("#query").fill("#265")
    find(".jump").click()
    expect(find("#elapsed")).to_have_text("01:53:00")
    expect(audience.locator(".headline")).to_contain_text("FourCast")
    expect(audience.locator("#figure")).to_be_hidden()
    find("#reveal").click()
    expect(audience.locator("#figure")).to_be_visible()
    expect(audience.locator("#figure")).to_contain_text("Cut succeeded")
    find(".mark").click()
    expect(find(".mark")).to_be_focused()
    expect(find("#count")).to_have_text("1 / 141 reviewed")
    with deck.expect_download() as pending:
        find("#export").click()
    path = Path(pending.value.path())
    log = json.loads(path.read_bytes())
    assert [w["number"] for w in log["works"] if w["reviewed"]] == [265]
    find(".mark").click()
    find("#coverage").set_input_files(str(path))
    expect(find("#count")).to_have_text("1 / 141 reviewed")
    find("#coverage").set_input_files({"name":"bad.json", "mimeType":"application/json", "buffer":b"{}"})
    expect(find("#status")).to_contain_text("No marks changed")
    find("#play").click()
    find("#play").press("ArrowRight")
    expect(audience.locator(".headline")).to_contain_text("Two questions")
    expect(find("#elapsed")).not_to_have_text("01:55:00")
    find("#play").click()
    find("#follow").check()
    expect(audience.locator(".headline")).to_contain_text("FourCast")
    find("#seek").fill("7199")
    find("#play").click()
    expect(find("#remaining")).to_have_text("End of show")
    expect(find("#elapsed")).to_have_text("02:00:00")
    expect(find("#play")).to_have_attribute("aria-label", "Start clock")
    expect(audience.locator(".headline")).to_contain_text("What changed")
    deck.set_viewport_size({"width":390, "height":820})
    assert deck.evaluate("document.documentElement.scrollWidth<=innerWidth")
    audience.close()
    deck.close()
    page.context.remove_listener("request", watch)
    assert not calls and not errors, (calls, errors)
    print("PASS ReviewStream presenter, clean audience, evidence, log recovery and two-hour boundary")


def institute_show(browser, url, screenshot=None):
    """Open the kit through its normal desk workflow in simulation."""
    from fourcast.kits import library_zip
    page = browser.new_page(viewport={"width": 1360, "height": 960}, accept_downloads=True)
    errors, commands, external = [], [], []
    page.context.on("request", lambda request: (
        commands.append(request.url) if request.url.endswith("/action") else
        external.append(request.url) if not request.url.startswith(url.split("#")[0]) else None))
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url)
    page.locator("#bundles").click()
    page.get_by_label("Search examples").fill("aii-2026")
    expect(page.locator(".libraryRow")).to_have_count(1)
    expect(page.locator(".libraryRow")).to_contain_text("166 public recordings")
    with page.expect_download() as download:
        page.locator(".libraryRow a[download]").click()
    assert Path(download.value.path()).read_bytes() == library_zip("aii-2026")
    with page.expect_popup() as pending:
        page.get_by_role("link", name="Watch list ↗").click()
    watch = pending.value
    expect(watch.locator(".recording")).to_have_count(166)
    assert watch.evaluate("!window.opener")
    watch.set_viewport_size({"width":390, "height":820})
    assert watch.evaluate("document.documentElement.scrollWidth<=innerWidth")
    watch.close()
    with page.expect_popup() as pending:
        page.get_by_role("link", name="Host guide ↗").click()
    host = pending.value
    link = host.get_by_role("link", name="Open slate 09")
    link.click()
    expect(host.locator("article:visible")).to_have_count(1)
    expect(host.locator("article:visible h1")).to_contain_text("Day 1")
    host.set_viewport_size({"width":1920,"height":1080})
    if screenshot:
        host.screenshot(path=screenshot)
    host.close()
    with page.expect_popup() as pending:
        page.get_by_role("link", name="Lecture edition ↗").click()
    lecture_tab = pending.value
    expect(lecture_tab.locator("main .cue")).to_have_count(9)
    expect(lecture_tab.get_by_role("link", name="LectureCreate source")).to_be_visible()
    lecture_tab.close()
    page.get_by_label("Search examples").fill("aii-screening")
    expect(page.locator(".libraryRow")).to_have_count(1)
    expect(page.locator(".libraryRow")).to_contain_text("45 min")
    with page.expect_download() as download:
        page.locator(".libraryRow a[download]").click()
    assert Path(download.value.path()).read_bytes() == library_zip("aii-screening")
    page.get_by_label("Search examples").fill("aii-2026")
    page.locator(".libraryRow button").click()
    page.get_by_role("button", name="Load rundown").click()
    expect(page.locator("#agenda .cueRow")).to_have_count(13)
    expect(page.locator("#showTitle")).to_have_text("Active Inference Institute · 2026 ReviewStream")
    assert not commands and not external and not errors, (commands, external, errors)
    page.locator(".cueRow").nth(8).click()
    page.locator("#cueSegment").click()
    expect(page.locator("#preview .sceneName")).to_have_text("Slides")
    assert len(commands) == 1
    page.close()
    print("PASS Institute watch list, cue slates, fork archive and simulated cue")


def library_show(browser, url, screenshot):
    from fourcast.kits import library_zip
    page = browser.new_page(viewport={"width": 1360, "height": 960},accept_downloads=True)
    page.set_default_timeout(8500)
    errors, writes = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda r: writes.append("action") if r.url.endswith("/action") else None)
    page.goto(url)
    page.locator("#bundles").click()
    original_program = page.locator("#program .sceneName").inner_text()
    search = page.get_by_label("Search examples")
    review_deck(page, search)
    search.fill("daf-")
    expect(page.locator(".libraryRow")).to_have_count(9)
    if screenshot:
        page.screenshot(path=screenshot)
    with page.expect_download() as pending:
        page.locator(".libraryRow a").first.click()
    assert Path(pending.value.path()).read_bytes() == library_zip("daf-01")
    search.fill("lightning")
    expect(page.locator(".libraryRow")).to_have_count(1)
    search.fill("daf-01")
    page.locator(".libraryRow button").click()
    expect(page.locator(".durationStrip span")).to_have_count(18)
    page.get_by_text("Inspect agenda",exact=True).click()
    expect(page.locator(".agendaPlan time").nth(2)).to_have_text("00:08:00")
    page.set_viewport_size({"width":375,"height":760})
    assert page.evaluate("document.querySelector('#dialog').scrollWidth<=document.querySelector('#dialog').clientWidth")
    page.set_viewport_size({"width":1360,"height":960})
    page.get_by_role("button", name="Load rundown").click()
    expect(page.locator("#showTitle")).to_contain_text("DAF ReviewStream 2026")
    expect(page.locator("#agenda .cueRow")).to_have_count(18)
    expect(page.locator("#program .sceneName")).to_have_text(original_program)
    page.locator(".cueRow").nth(2).click()
    page.locator("#cueSegment").click()
    expect(page.locator("#preview .sceneName")).to_have_text("Slides")
    print("PASS library search, ZIP, timing, narrow layout and DAF ReviewStream cue")
    # Selecting the next title uses the very same scene. Arrow keys only browse.
    locate = page.locator
    rows = locate(".cueRow")
    locate("#cut").click()
    expect(locate("#program .sceneName")).to_have_text("Slides")
    assert len(writes) == 2
    locate("#defer").click()
    rows.nth(3).click()
    locate("#done").click()
    rows.nth(1).click()
    locate("#goTimer").click()
    rows.nth(1).focus()
    page.keyboard.press("ArrowDown")
    expect(rows.nth(4)).to_be_focused()
    expect(rows.nth(1)).to_have_attribute("aria-current", "true")
    expect(locate("#goTimer")).to_have_text("Pause")
    page.keyboard.press("ArrowUp")
    expect(rows.nth(1)).to_be_focused()
    page.keyboard.press("End")
    expect(rows.last).to_be_focused()
    page.keyboard.press("ArrowDown")
    expect(rows.first).to_be_focused()
    page.keyboard.press("ArrowUp")
    page.keyboard.press("Home")
    page.keyboard.press("ArrowDown")
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    expect(rows.nth(4)).to_have_attribute("aria-current", "true")
    expect(rows.nth(4)).to_be_focused()
    expect(locate("#goTimer")).to_have_text("Start")
    expect(locate("#handoff")).to_contain_text("Check the title on Program")
    locate("#pendingSegment").click()
    expect(rows.nth(5)).to_have_attribute("aria-current", "true")
    expect(locate("#handoff")).to_be_visible()
    assert len(writes) == 2
    print("PASS pending navigation, focus, status skipping and same-scene handoff without OBS writes")
    # Hide a successful simulated transition behind a 503. A state poll or
    # same-tab reload must not erase the review or repeat the command.
    page.evaluate("""() => {
      const request=window.fetch.bind(window);
      window.fetch=async (path,options)=>{
        const reply=await request(path,options);
        if (path!=='/action' || !reply.ok) return reply;
        return new Response(JSON.stringify({error:'Command unconfirmed.'}),{status:503});
      };
    }""")
    locate("#cut").click()
    expect(locate("#reviewHeading")).to_contain_text("Unconfirmed cut")
    expect(locate("#reviewBefore")).to_contain_text("Program · Slides")
    expect(locate("#reviewNow")).to_contain_text("Program · " + original_program)
    expect(locate("#cut")).to_be_disabled()
    expect(locate("#cueSegment")).to_be_disabled()
    assert page.evaluate("""()=>Object.keys(JSON.parse(sessionStorage.getItem('unconfirmedCommand')))
        .sort().join(',')==='before,take,title'""")
    page.reload()
    expect(locate("#reviewChecked")).to_be_enabled()
    expect(locate("#reviewNow")).to_contain_text("Program · " + original_program)
    expect(locate("#handoff")).to_be_hidden()
    for width in (320, 390, 830, 1100):
        page.set_viewport_size({"width":width,"height":800})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), width
    expect(locate("#fade")).to_be_disabled()
    expect(locate(".scene").first).to_be_disabled()
    expect(locate(".channel input").first).to_be_disabled()
    locate("#outputs").click()
    expect(page.get_by_role("button",name="Start recording")).to_be_disabled()
    locate("#close").click()
    locate("#reviewChecked").click()
    expect(locate("#review")).to_be_hidden()
    expect(locate("#cut")).to_be_enabled()
    assert len(writes)==3 and not errors
    print("PASS unconfirmed Cut, preserved observations, reload, output lock and local acknowledgment")
    # A known refusal only concerns the attempted command. It must not
    # leave an outstanding review after the normal refusal dialog closes.
    page.set_viewport_size({"width":390,"height":844})
    rows.nth(5).focus()
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Space")
    expect(rows.nth(6)).to_have_attribute("aria-current","true")
    for code in (409, 429):
        page.route("**/action", lambda route: route.fulfill(status=code, json={"error":"Recheck state."}), times=1)
        locate("#cueSegment").click()
        expect(locate("#dialog")).to_be_visible()
        expect(locate("#dialogTitle")).to_have_text("Check OBS")
        expect(locate("#review")).to_be_hidden()
        assert page.evaluate("sessionStorage.getItem('unconfirmedCommand')===null")
        locate("#close").click()
        expect(locate("#cueSegment")).to_be_enabled()
    assert len(writes)==5 and not errors
    # A new bridge on this origin must not inherit private labels or suppress its launch.
    page.evaluate("""() => {
        sessionStorage.setItem('desk','previous-launch');
        sessionStorage.setItem('launchConsumed','previous');
        sessionStorage.setItem('launchPending','previous');
        sessionStorage.setItem('unconfirmedCommand',JSON.stringify({before:'Old room'}));
    }""")
    page.goto("about:blank")
    page.goto(url)
    expect(locate("#program img")).to_be_visible()
    expect(locate("#review")).to_be_hidden()
    assert page.evaluate("""()=>sessionStorage.getItem('unconfirmedCommand')===null &&
        sessionStorage.getItem('launchPending')===null &&
        sessionStorage.getItem('launchConsumed')!=='previous'""")
    assert len(writes)==5 and not errors
    page.close()
    print("PASS refused and busy actions recover without an unresolved command")


def _review_png(size, color):
    from PIL import Image
    buffer = BytesIO()
    Image.new("RGB", size, color).save(buffer, "PNG")
    return buffer.getvalue()


def _review_stage(root):
    """Bound offline test server with a synthetic ReviewStream art pack."""
    from PIL import Image
    from fourcast import year
    from fourcast.rehearsal import source_item
    from fourcast.review_obs import Review, artwork, manifest

    book = year.edition()
    folder = root / "cards"
    folder.mkdir()
    palette = [_review_png((1920, 1080), color) for color in ("black", "white", "blue")]
    for (index, reveal), name in artwork(book):
        (folder / name).write_bytes(palette[(index + reveal) % 3])
    (root / "artwork.json").write_text(json.dumps(manifest(book, folder)))
    binding = dict(scenes=[str(n) for n in range(31)], sha256=book["agenda_sha256"],
                   profile="Rehearsal", collection="Practice show")
    plan = dict(sha256=book["agenda_sha256"], binding=binding)
    panel = Review(plan, root)

    class ReviewRehearsal(Rehearsal):
        def __init__(self):
            super().__init__()
            self.calls = []
            self.program, self.preview = panel.scenes[:2]
            self.layers, self.paths = {}, {}
            for number, name in enumerate(panel.scenes, 1):
                self.layers[name] = [source_item(name, 1, f"Review card {number:02}", "image_source")]
                index = next(i for i, card in enumerate(panel.cards) if card["cue"] == number)
                self.paths[name + "-1"] = str(panel.paths[index, False])

        def call(self, request, **params):
            if not request.startswith("Get"):
                self.calls.append(request)
            source = params.get("inputUuid")
            if request == "GetOutputList":
                return {"outputs": []}
            if request == "GetInputSettings":
                return dict(inputKind="image_source", inputSettings={"file": self.paths[source]})
            if request == "SetInputSettings":
                self.paths[source] = params["inputSettings"]["file"]
                return {}
            if request == "GetSourceScreenshot":
                with Image.open(self.paths[params["sourceUuid"] + "-1"]) as image:
                    color = image.getpixel((0, 0))
                return {"imageData": "data:image/png;base64,"
                        + b64encode(_review_png((640, 360), color)).decode()}
            result = super().call(request, **params)
            if request == "GetVersion":
                result["availableRequests"].append("GetOutputList")
            if request == "GetCurrentSceneTransition":
                result["transitionKind"] = "fade_transition"
            return result

    link = ReviewRehearsal()
    return Server(Console(link, mode="test", binding=binding), launch=plan, review=panel), panel, link


def review_stage(browser):
    """Drive the opt-in /review-stage presenter and its background holds."""
    with TemporaryDirectory() as temp:
        stage, panel, link = _review_stage(Path(temp))
        worker = threading.Thread(target=stage.serve_forever, daemon=True)
        worker.start()
        try:
            page = browser.new_page(viewport={"width": 1360, "height": 960})
            page.set_default_timeout(8000)
            errors, external, steps = [], [], []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on("request", lambda request: external.append(request.url)
                    if not request.url.startswith((stage.origin, "data:", "blob:")) else None)
            page.on("request", lambda request: steps.append(request.url)
                    if request.url.endswith("/review-step") else None)
            page.goto(stage.origin + "/review-stage#" + panel.key)
            locate = page.locator
            expect(locate("#obsLink")).to_be_visible()
            expect(locate("#obsState")).to_contain_text("Offline test")
            # Link the current card, then advance the deck to a new cue.
            locate("#obsFollow").click()
            expect(locate("#obsLink")).to_have_attribute("data-state", "follow")
            locate("#forward").click()
            expect(locate("#heading")).to_have_text("Light for a lost ant")
            expect(locate("#obsState")).to_contain_text("Following · Cue 03")
            assert link.program == panel.scenes[2]
            # An advance while a step is in flight must not be queued.
            original = panel.present
            panel.present = lambda desk, data: (time.sleep(.8), original(desk, data))[1]
            try:
                locate("#forward").click()
                page.wait_for_function("document.body.classList.contains('sending')")
                locate("#forward").click()
                expect(locate("#stepIndex")).to_have_text("2 / 130")
                expect(locate("#obsLink")).to_have_attribute("data-state", "follow")
                expect(locate("#stepIndex")).to_have_text("2 / 130")
            finally:
                panel.present = original
            # Dragging the scrubber stays local; only the released position sends.
            before = len(steps)
            page.evaluate("""() => {
              const seek=document.getElementById("seek");
              seek.value=1800;
              seek.dispatchEvent(new Event("input",{bubbles:true}));
            }""")
            expect(locate("#elapsed")).to_have_text("00:30:00")
            page.wait_for_timeout(300)
            assert len(steps) == before, steps
            target = next(card for card in panel.cards if card["start"] <= 1800 < card["end"])
            page.evaluate("() => document.getElementById('seek')"
                          ".dispatchEvent(new Event('change',{bubbles:true}))")
            expect(locate("#obsState")).to_contain_text(f"Following · Cue {target['cue']:02}")
            assert len(steps) == before + 1, steps
            # A stamp change made outside this deck must pause the link.
            panel.revision += 1
            page.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")
            expect(locate("#obsLink")).to_have_attribute("data-state", "hold")
            expect(locate("#obsDetail")).to_contain_text("OBS changed outside this deck.")
            # Reconnect, start the deck clock and hide the tab: the link must hold.
            locate("#obsFollow").click()
            expect(locate("#obsFollow")).to_be_enabled()
            locate("#obsFollow").click()
            expect(locate("#obsLink")).to_have_attribute("data-state", "follow")
            locate("#play").click()
            locate("#follow").check()
            latest = len(steps)
            page.evaluate("""() => {
              Object.defineProperty(document,"hidden",{configurable:true,get:()=>true});
              document.dispatchEvent(new Event("visibilitychange"));
            }""")
            expect(locate("#obsLink")).to_have_attribute("data-state", "hold")
            expect(locate("#obsDetail")).to_contain_text("Automatic steps stopped in the background.")
            page.wait_for_timeout(300)
            assert len(steps) == latest, steps
            assert not errors and not external, (errors, external)
            page.close()
            print("PASS /review-stage link, in-flight suppression, seek release and hidden-tab hold")
        finally:
            stage.shutdown()
            stage.server_close()
            worker.join(2)


def review_capture(browser, destination):
    """Illustrate an unconfirmed action that never reached dispatch."""
    with Server(Console(Rehearsal(), mode="rehearsal")) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            page = browser.new_page(viewport={"width": 1240, "height": 920}, device_scale_factor=2)
            page.set_default_timeout(10000)
            page.goto(server.launch_url())
            locate = page.locator
            expect(locate("#program img")).to_be_visible()
            locate("#bundles").click()
            page.get_by_role("button", name="ReviewStream · Year in review").click()
            page.get_by_role("button", name="Load rundown").click()
            locate(".cueRow").nth(1).click()
            locate("#cueSegment").click()
            expect(locate("#preview .sceneName")).to_have_text("Slides")
            locate("#cut").click()
            expect(locate("#program .sceneName")).to_have_text("Slides")
            locate(".cueRow").nth(2).click()
            expect(locate("#handoff")).to_be_visible()
            expect(locate("#toast")).to_be_hidden()
            page.route("**/action", lambda route: route.fulfill(status=503, json={"error": "Unconfirmed."}))
            locate("#cut").click()
            expect(locate("#reviewChecked")).to_be_enabled()
            expect(locate("#reviewNow")).to_contain_text("Program · Slides")
            expect(locate("#handoff")).to_be_visible()
            expect(locate("#cueSegment")).to_be_disabled()
            page.mouse.move(0, 0)
            for bus in ("#program", "#preview"):
                expect(locate(bus + " img")).to_be_visible()
                locate(bus + " img").evaluate("img => img.decode()")
            page.screenshot(path=destination)
            page.close()
            print("PASS held Cut and refreshed review in a separate rehearsal")
        finally:
            server.shutdown()
            worker.join(2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--screenshot", type=Path, help="Save a simulated dashboard screenshot"
    )
    parser.add_argument("--audio-screenshot", type=Path, help="Save the local audio comparison")
    parser.add_argument("--mobile-screenshot", type=Path, help="Save a narrow rehearsal with a pinned cue")
    parser.add_argument("--solar-screenshot", type=Path, help="Save the SynthOBS rehearsal monitors")
    parser.add_argument("--library-screenshot", type=Path, help="Save the searchable episode catalog")
    parser.add_argument("--review-screenshot", type=Path, help="Save an unconfirmed Cut rehearsal")
    parser.add_argument("--institute-screenshot", type=Path, help="Save a clean Institute cue slate")
    args = parser.parse_args()
    with (
        Server(Console(Rehearsal(), mode="rehearsal")) as server,
        sync_playwright() as p,
    ):
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
            try:
                if args.review_screenshot:
                    review_capture(browser, args.review_screenshot)
                resume_cue(browser, server.launch_url(), args.mobile_screenshot, args.audio_screenshot)
                interruptions(browser, server.launch_url())
                exercise(browser, server.launch_url(), args.screenshot)
                # Use a clean simulated collection, independent of the mixer and crop exercise.
                with Server(Console(Rehearsal(), mode="rehearsal")) as show:
                    worker = threading.Thread(target=show.serve_forever, daemon=True)
                    worker.start()
                    try:
                        solar_show(browser, show.launch_url(), args.solar_screenshot)
                        institute_show(browser, show.launch_url(), args.institute_screenshot)
                        library_show(browser, show.launch_url(), args.library_screenshot)
                        review_stage(browser)
                    finally:
                        show.shutdown()
                        worker.join(2)
            finally:
                browser.close()
        finally:
            server.shutdown()
            t.join(2)


if __name__ == "__main__":
    main()
