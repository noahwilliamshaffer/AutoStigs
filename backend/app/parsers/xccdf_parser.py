"""
XCCDF (Extensible Configuration Checklist Description Format) parser.
Handles SCAP XCCDF 1.2 benchmark files published by DISA.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List
from lxml import etree

XCCDF_NS = "http://checklists.nist.gov/xccdf/1.2"


@dataclass
class XCCDFRule:
    rule_id: str
    group_id: str
    title: str
    description: str
    check_text: str
    fix_text: str
    severity: str
    version: str


@dataclass
class XCCDFBenchmark:
    benchmark_id: str
    title: str
    version: str
    release: str
    rules: List[XCCDFRule] = field(default_factory=list)


def parse_xccdf(content: bytes) -> XCCDFBenchmark:
    """Parse an XCCDF 1.2 benchmark XML file."""
    root = etree.fromstring(content)

    benchmark_id = root.get("id", "")
    title = root.findtext(f"{{{XCCDF_NS}}}title", default="")

    version_el = root.find(f"{{{XCCDF_NS}}}version")
    version = version_el.text.strip() if version_el is not None and version_el.text else ""
    release = version_el.get("update", "") if version_el is not None else ""

    rules: List[XCCDFRule] = []
    for group in root.findall(f".//{{{XCCDF_NS}}}Group"):
        group_id = group.get("id", "")
        for rule in group.findall(f"{{{XCCDF_NS}}}Rule"):
            rule_id = rule.get("id", "")
            severity = rule.get("severity", "medium")
            rule_title = rule.findtext(f"{{{XCCDF_NS}}}title", default="")
            description = _strip_xml(rule.findtext(f"{{{XCCDF_NS}}}description", default=""))
            version_str = rule.findtext(f"{{{XCCDF_NS}}}version", default="")

            check_text = ""
            check_el = rule.find(f".//{{{XCCDF_NS}}}check-content")
            if check_el is not None and check_el.text:
                check_text = check_el.text.strip()

            fix_text = ""
            fix_el = rule.find(f"{{{XCCDF_NS}}}fixtext")
            if fix_el is not None and fix_el.text:
                fix_text = fix_el.text.strip()

            rules.append(XCCDFRule(
                rule_id=rule_id,
                group_id=group_id,
                title=rule_title,
                description=description,
                check_text=check_text,
                fix_text=fix_text,
                severity=severity,
                version=version_str,
            ))

    return XCCDFBenchmark(
        benchmark_id=benchmark_id,
        title=title,
        version=version,
        release=release,
        rules=rules,
    )


def _strip_xml(text: str) -> str:
    """Remove XML/HTML tags embedded in XCCDF description fields."""
    try:
        el = etree.fromstring(f"<root>{text}</root>")
        return " ".join(el.itertext()).strip()
    except Exception:
        return text
