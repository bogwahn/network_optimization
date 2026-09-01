"""Incident classification decision tree."""

from __future__ import annotations

from .domain import Classification, ClassificationResult, IncidentBundle


class WanIncidentClassifier:
    """Classifies incidents using layered probe and LED evidence."""

    ONT_LOS_MARKERS = {"ont_los", "los", "alarm", "ont_alarm"}

    def classify(self, bundle: IncidentBundle) -> ClassificationResult:
        lan_ok = self._layer_ok(bundle, "lan")
        wan_ok = self._layer_ok(bundle, "wan")
        dns_ok = self._layer_ok(bundle, "dns")
        http_ok = self._layer_ok(bundle, "http")
        nas_ok = self._nas_ok(bundle)
        ont_los = self._ont_los(bundle)

        evidence: list[str] = [
            f"lan_ok={lan_ok}",
            f"wan_ok={wan_ok}",
            f"dns_ok={dns_ok}",
            f"http_ok={http_ok}",
            f"ont_los={ont_los}",
        ]

        if not lan_ok:
            return ClassificationResult(
                classification=Classification.MESH_LAN,
                recommended_action="Check gateway LAN, mesh backhaul, and Ethernet to primary node.",
                confidence="high",
                evidence=evidence,
            )

        if not wan_ok:
            if ont_los:
                if self._ont_uptime_unstable(bundle):
                    return ClassificationResult(
                        classification=Classification.ONT_CPE,
                        recommended_action="Reseat fiber at ONT, verify ONT power, request ONT swap if resets continue.",
                        confidence="medium",
                        evidence=evidence + ["ont_uptime_unstable"],
                    )
                return ClassificationResult(
                    classification=Classification.FIBER_PLANT,
                    recommended_action="Call Spectrum; request ONT optical levels and connector inspection at entry box.",
                    confidence="high",
                    evidence=evidence,
                )
            return ClassificationResult(
                classification=Classification.GATEWAY_WAN,
                recommended_action="Log evidence, then reboot gateway once; request Spectrum CPE swap if recurring.",
                confidence="medium",
                evidence=evidence,
            )

        if wan_ok and dns_ok and http_ok and ont_los:
            if nas_ok:
                return ClassificationResult(
                    classification=Classification.LED_FALSE_POSITIVE,
                    recommended_action="Log probe-OK + LED-red episodes; escalate to Spectrum if chronic.",
                    confidence="medium",
                    evidence=evidence + ["all_app_probes_ok"],
                )
            return ClassificationResult(
                classification=Classification.MESH_LAN,
                recommended_action="WAN probes OK but NAS/LAN target failed; check mesh LAN path.",
                confidence="medium",
                evidence=evidence,
            )

        if wan_ok and dns_ok and http_ok and bundle.led_snapshot and bundle.led_snapshot.reported_leds:
            return ClassificationResult(
                classification=Classification.LED_FALSE_POSITIVE,
                recommended_action="Probes healthy despite reported LEDs; capture admin scrape deltas over time.",
                confidence="medium",
                evidence=evidence,
            )

        if ont_los and not wan_ok:
            return ClassificationResult(
                classification=Classification.NEW_INSTALL_DEFECT,
                recommended_action="Escalate immediately — new fiber install with recurring ONT LOS.",
                confidence="high",
                evidence=evidence,
            )

        return ClassificationResult(
            classification=Classification.UNKNOWN,
            recommended_action="Continue watch-mode logging and capture LED snapshot on next episode.",
            confidence="low",
            evidence=evidence,
        )

    def _layer_ok(self, bundle: IncidentBundle, layer: str) -> bool:
        layer_results = [r for r in bundle.probe_results if r.layer == layer]
        return bool(layer_results) and all(r.success for r in layer_results)

    def _nas_ok(self, bundle: IncidentBundle) -> bool:
        nas_results = [
            r
            for r in bundle.probe_results
            if r.layer == "lan" and r.target not in ("192.168.1.1",) and "192.168" in r.target
        ]
        if not nas_results:
            return True
        return all(r.success for r in nas_results)

    def _ont_los(self, bundle: IncidentBundle) -> bool:
        snapshot = bundle.led_snapshot
        if snapshot and snapshot.reported_leds:
            normalized = {led.lower() for led in snapshot.reported_leds}
            if normalized & self.ONT_LOS_MARKERS:
                return True

        if snapshot and snapshot.ont_scrape:
            scrape = snapshot.ont_scrape
            los_state = str(scrape.get("los_state", "")).lower()
            alarm_state = str(scrape.get("alarm_state", "")).lower()
            if any(token in los_state for token in ("down", "red", "alarm", "fail")):
                return True
            if any(token in alarm_state for token in ("active", "red", "alarm", "fail")):
                return True
        return False

    def _ont_uptime_unstable(self, bundle: IncidentBundle) -> bool:
        scrape = bundle.led_snapshot.ont_scrape if bundle.led_snapshot else None
        if not scrape:
            return False
        uptime = str(scrape.get("uptime", "")).strip()
        if not uptime:
            return False
        return uptime.startswith("0") or "00:" in uptime[:5]
