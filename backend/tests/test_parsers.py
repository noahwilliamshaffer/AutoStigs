"""
Tests for CKL, XCCDF, and Nessus parsers.
All tests use in-memory XML fixtures — no file I/O or network required.
"""
import pytest
from app.parsers.ckl_parser import parse_ckl, CKLDocument
from app.parsers.xccdf_parser import parse_xccdf, XCCDFBenchmark
from app.parsers.nessus_parser import parse_nessus, NessusReport, severity_to_str


class TestCKLParser:
    def test_parse_returns_ckl_document(self, sample_ckl_bytes):
        doc = parse_ckl(sample_ckl_bytes)
        assert isinstance(doc, CKLDocument)

    def test_host_info_extracted(self, sample_ckl_bytes):
        doc = parse_ckl(sample_ckl_bytes)
        assert doc.host.hostname == "WIN-SERVER-01"
        assert doc.host.ip == "192.168.1.10"

    def test_finding_count(self, sample_ckl_bytes):
        doc = parse_ckl(sample_ckl_bytes)
        assert len(doc.findings) == 1

    def test_finding_fields(self, sample_ckl_bytes):
        finding = parse_ckl(sample_ckl_bytes).findings[0]
        assert finding.vuln_id == "V-254254"
        assert finding.rule_id == "SV-254254r958364_rule"
        assert finding.severity == "high"
        assert finding.status == "Open"

    def test_stig_metadata(self, sample_ckl_bytes):
        doc = parse_ckl(sample_ckl_bytes)
        assert doc.stig_title == "Windows Server 2022 STIG"
        assert doc.benchmark_id == "Windows_Server_2022_STIG"


class TestXCCDFParser:
    def test_parse_returns_benchmark(self, sample_xccdf_bytes):
        bm = parse_xccdf(sample_xccdf_bytes)
        assert isinstance(bm, XCCDFBenchmark)

    def test_benchmark_id(self, sample_xccdf_bytes):
        bm = parse_xccdf(sample_xccdf_bytes)
        assert bm.benchmark_id == "Windows_Server_2022_STIG"

    def test_rule_count(self, sample_xccdf_bytes):
        bm = parse_xccdf(sample_xccdf_bytes)
        assert len(bm.rules) == 1

    def test_rule_severity(self, sample_xccdf_bytes):
        rule = parse_xccdf(sample_xccdf_bytes).rules[0]
        assert rule.severity == "high"
        assert rule.rule_id == "SV-254254r958364_rule"


class TestNessusParser:
    def test_parse_returns_report(self, sample_nessus_bytes):
        report = parse_nessus(sample_nessus_bytes)
        assert isinstance(report, NessusReport)

    def test_plugin_count(self, sample_nessus_bytes):
        report = parse_nessus(sample_nessus_bytes)
        assert len(report.plugins) == 1

    def test_stig_rule_id_extracted(self, sample_nessus_bytes):
        plugin = parse_nessus(sample_nessus_bytes).plugins[0]
        assert plugin.stig_rule_id == "SV-254254r958364_rule"

    def test_severity_mapping(self):
        assert severity_to_str(3) == "high"
        assert severity_to_str(2) == "medium"
        assert severity_to_str(1) == "low"
        assert severity_to_str(0) == "info"
