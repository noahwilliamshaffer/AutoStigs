"""
Nessus .nessus XML parser.
Extracts plugin findings that correspond to STIG checks via xref tags.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional
from lxml import etree


@dataclass
class NessusPlugin:
    plugin_id: str
    plugin_name: str
    family: str
    severity: int  # 0=Info 1=Low 2=Medium 3=High 4=Critical
    host: str
    port: str
    description: str
    solution: str
    plugin_output: str
    stig_rule_id: Optional[str] = None


@dataclass
class NessusReport:
    report_name: str
    plugins: List[NessusPlugin] = field(default_factory=list)


def parse_nessus(content: bytes) -> NessusReport:
    """Parse a .nessus XML export file."""
    root = etree.fromstring(content)
    report = root.find("Report")
    report_name = report.get("name", "") if report is not None else ""

    plugins: List[NessusPlugin] = []
    if report is None:
        return NessusReport(report_name=report_name)

    for host in report.findall("ReportHost"):
        hostname = host.get("name", "")
        for item in host.findall("ReportItem"):
            stig_rule_id: Optional[str] = None
            for xref in item.findall("xref"):
                if xref.text and "STIG:" in xref.text:
                    stig_rule_id = xref.text.split("STIG:")[-1].strip()
                    break

            plugins.append(NessusPlugin(
                plugin_id=item.get("pluginID", ""),
                plugin_name=item.get("pluginName", ""),
                family=item.get("pluginFamily", ""),
                severity=int(item.get("severity", "0")),
                host=hostname,
                port=item.get("port", ""),
                description=item.findtext("description", default=""),
                solution=item.findtext("solution", default=""),
                plugin_output=item.findtext("plugin_output", default=""),
                stig_rule_id=stig_rule_id,
            ))

    return NessusReport(report_name=report_name, plugins=plugins)


def severity_to_str(severity: int) -> str:
    return {0: "info", 1: "low", 2: "medium", 3: "high", 4: "critical"}.get(severity, "medium")
