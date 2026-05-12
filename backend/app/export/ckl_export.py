"""
CKL export — generates DISA STIG Viewer 3.x compatible .ckl XML files
from StigPackage + Finding ORM records.
"""
from __future__ import annotations
from typing import List
from lxml import etree
from ..db.models.stig import StigPackage
from ..db.models.finding import Finding

_STATUS_MAP = {
    "open": "Open",
    "not_a_finding": "NotAFinding",
    "not_applicable": "Not_Applicable",
    "not_reviewed": "Not_Reviewed",
}


def generate_ckl(pkg: StigPackage, findings: List[Finding]) -> bytes:
    """Serialize a StigPackage and its findings to CKL XML bytes."""
    root = etree.Element("CHECKLIST")

    asset = etree.SubElement(root, "ASSET")
    _sub(asset, "ROLE", "None")
    _sub(asset, "ASSET_TYPE", "Computing")
    _sub(asset, "HOST_NAME", "")
    _sub(asset, "HOST_IP", "")
    _sub(asset, "HOST_MAC", "")
    _sub(asset, "HOST_FQDN", "")
    _sub(asset, "TECH_AREA", "")
    _sub(asset, "TARGET_KEY", "")
    _sub(asset, "WEB_OR_DATABASE", "false")
    _sub(asset, "WEB_DB_SITE", "")
    _sub(asset, "WEB_DB_INSTANCE", "")

    stigs = etree.SubElement(root, "STIGS")
    istig = etree.SubElement(stigs, "iSTIG")

    stig_info = etree.SubElement(istig, "STIG_INFO")
    _si_data(stig_info, "version", pkg.version)
    _si_data(stig_info, "classification", "UNCLASSIFIED")
    _si_data(stig_info, "customname", "")
    _si_data(stig_info, "stigid", pkg.benchmark_id)
    _si_data(stig_info, "description", "")
    _si_data(stig_info, "filename", f"{pkg.benchmark_id}.xml")
    _si_data(stig_info, "releaseinfo", f"Release: {pkg.release}")
    _si_data(stig_info, "title", pkg.title)
    _si_data(stig_info, "uuid", "")
    _si_data(stig_info, "notice", "")
    _si_data(stig_info, "source", "DISA")

    for finding in findings:
        vuln = etree.SubElement(istig, "VULN")
        _stig_data(vuln, "Vuln_Num", finding.vuln_id)
        _stig_data(vuln, "Severity", finding.severity.value)
        _stig_data(vuln, "Group_Title", finding.group_id)
        _stig_data(vuln, "Rule_ID", finding.rule_id)
        _stig_data(vuln, "Rule_Ver", finding.rule_id)
        _stig_data(vuln, "Rule_Title", finding.title)
        _stig_data(vuln, "Vuln_Discuss", finding.description or "")
        _stig_data(vuln, "Check_Content", finding.check_text or "")
        _stig_data(vuln, "Fix_Text", finding.fix_text or "")
        _sub(vuln, "STATUS", _STATUS_MAP.get(finding.status.value, "Not_Reviewed"))
        _sub(vuln, "FINDING_DETAILS", finding.ai_draft or finding.reviewer_notes or "")
        _sub(vuln, "COMMENTS", finding.reviewer_notes or "")
        _sub(vuln, "SEVERITY_OVERRIDE", "")
        _sub(vuln, "SEVERITY_JUSTIFICATION", "")

    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def _sub(parent: etree._Element, tag: str, text: str = "") -> etree._Element:
    el = etree.SubElement(parent, tag)
    el.text = text
    return el


def _si_data(parent: etree._Element, name: str, value: str) -> None:
    si = etree.SubElement(parent, "SI_DATA")
    _sub(si, "SID_NAME", name)
    _sub(si, "SID_DATA", value)


def _stig_data(parent: etree._Element, attr: str, value: str) -> None:
    sd = etree.SubElement(parent, "STIG_DATA")
    _sub(sd, "VULN_ATTRIBUTE", attr)
    _sub(sd, "ATTRIBUTE_DATA", value)
