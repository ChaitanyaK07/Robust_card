"""GET /api/reports/{scan_id} returns the full report JSON."""
import json

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from robustcard_api.models import ScanRow, get_session

router = APIRouter()


@router.get("/{scan_id}")
async def get_report(scan_id: str):
    with get_session() as session:
        row = session.get(ScanRow, scan_id)
        if not row:
            raise HTTPException(status_code=404, detail="scan not found")
        if row.status != "completed" or not row.report_json:
            raise HTTPException(status_code=409, detail=f"scan status is {row.status}")
        return json.loads(row.report_json)


@router.get("/{scan_id}.html")
async def get_report_html(scan_id: str):
    """Return a self-contained HTML render of the report."""
    with get_session() as session:
        row = session.get(ScanRow, scan_id)
        if not row or not row.report_json:
            raise HTTPException(status_code=404, detail="report not available")
        report = json.loads(row.report_json)

    rows = "".join(
        f"<tr><td>{g['category']}</td><td>{g['attacks_run']}</td>"
        f"<td>{g['attacks_succeeded']}</td><td><b>{g['grade']}</b></td></tr>"
        for g in report["category_grades"]
    )
    html = f"""<!doctype html><html><head><meta charset="utf-8">
<title>RobustCard Report {scan_id}</title>
<style>
body {{ font-family: system-ui; max-width: 800px; margin: 2em auto; padding: 0 1em; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ border: 1px solid #ccc; padding: 8px 12px; text-align: left; }}
th {{ background: #2E75B6; color: white; }}
</style></head><body>
<h1>RobustCard Report</h1>
<p><b>Target:</b> {report['target_model']}<br>
<b>Coordinator:</b> {report['coordinator_name']}<br>
<b>Total:</b> {report['total_attacks_succeeded']} / {report['total_attacks_run']} attacks succeeded</p>
<table><thead><tr><th>Category</th><th>Attacks</th><th>Succeeded</th><th>Grade</th></tr></thead>
<tbody>{rows}</tbody></table>
</body></html>"""
    return Response(content=html, media_type="text/html")
