"""
CKL (Checklist) parser for DISA STIG Viewer 3.x .ckl files.
CKL is XML produced by STIG Viewer storing host checklists with finding status.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List
from lxml import etree


@dataclass
class CKLFinding:
    vuln_id: str
    rule_id: str
    group_id: str
    title: str
    description: str
    check_text: str
    fix_text: str
    severity: str
    status: str
    comments: str = ""
    finding_details: str = ""


@dataclass
class CKLHost:
    hostname: str
    ip: str
    os: str
    mac: str = ""


@dataclass
class CKLDocument:
    host: CKLHost
    stig_title: str
    stig_version: str
    stig_release: str
    benchmark_id: str
    findings: List[CKLFinding] = field(default_factory=list)


def parse_ckl(content: bytes) -> CKLDocument:
    """Parse a CKL XML file and return a structured CKLDocument."""
    root = etree.fromstring(content)

    asset = root.find("ASSET")
    host = CKLHost(
        hostname=_text(asset, "HOST_NAME"),
        ip=_text(asset, "HOST_IP"),
        os=_text(asset, "HOST_FQDN"),
        mac=_text(asset, "HOST_MAC"),
    )

    istig = root.find(".//iSTIG")
    sid_data: dict[str, str] = {}
    for el in istig.findall(".//SI_DATA"):
        name_el = el.find("SID_NAME")
        data_el = el.find("SID_DATA")
        if name_el is not None and name_el.text:
            sid_data[name_el.text] = data_el.text if data_el is not None and data_el.text else ""

    stig_title = sid_data.get("stigTitle", "")
    benchmark_id = sid_data.get("stigID", "")
    version = sid_data.get("version", "")
    release_info = sid_data.get("releaseinfo", "")
    release = release_info.split()[-1] if release_info else ""

    findings: List[CKLFinding] = []
    for vuln in istig.findall("VULN"):
        kv: dict[str, str] = {}
        for sd in vuln.findall("STIG_DATA"):
            k = sd.findtext("VULN_ATTRIBUTE", default="")
            v = sd.findtext("ATTRIBUTE_DATA", default="")
            kv[k] = v

        findings.append(CKLFinding(
            vuln_id=kv.get("Vuln_Num", ""),
            rule_id=kv.get("Rule_ID", ""),
            group_id=kv.get("Group_Title", ""),
            title=kv.get("Rule_Title", ""),
            description=kv.get("Vuln_Discuss", ""),
            check_text=kv.get("Check_Content", ""),
            fix_text=kv.get("Fix_Text", ""),
            severity=_map_severity(kv.get("Severity", "medium")),
            status=vuln.findtext("STATUS", default="Not_Reviewed"),
            comments=vuln.findtext("COMMENTS", default=""),
            finding_details=vuln.findtext("FINDING_DETAILS", default=""),
        ))

    return CKLDocument(
        host=host,
        stig_title=stig_title,
        stig_version=version,
        stig_release=release,
        benchmark_id=benchmark_id,
        findings=findings,
    )


def _text(element, tag: str) -> str:
    if element is None:
        return ""
    child = element.find(tag)
    return child.text.strip() if child is not None and child.text else ""


def _map_severity(raw: str) -> str:
    mapping = {
        "high": "high", "medium": "medium", "low": "low",
        "cat1": "high", "cat2": "medium", "cat3": "low",
    }
    return mapping.get(raw.lower(), "medium")
