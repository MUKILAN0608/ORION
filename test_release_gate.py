from report.report_generator import generate_report, _validate_release_gate
import json

print("=" * 70)
print("FINAL SMOKE TEST - AUTO-CONSISTENCY RELEASE GATE")
print("=" * 70)

eval_data = {
    'total_score': 0.78,
    'feasibility_score': 0.75,
    'reproducibility_score': 0.72
}

report = generate_report(
    goal='Goal: Develop multi-horizon PM2.5 forecasting framework integrating meteorological forcing.',
    gap='Gap: Current models lack validated PSH metric and physics-grounded memory mapping.',
    plan='Plan: PSH = max H where E_model(h) < E_baseline(h) and p_DM(h) < 0.05 contiguously. L_mem from autocorrelation e-folding tau. E_b(h) = min over baselines. 5-min raw data resampled to 15-min. Use Beijing Multi-Site (UCI), OpenAQ, ERA5 (ECMWF). Train/val/test chronological split. Diebold-Mariano @ alpha=0.05.',
    evaluation=eval_data,
    reflection='Reflection: Frame as methodological framework not theoretical breakthrough. Conservative novelty claims.',
    topic='AI-based multi-horizon PM2.5 forecasting',
    strict_domain_lock=True
)

gate_status = _validate_release_gate(report, 'AI-based multi-horizon PM2.5 forecasting')

print(f"\nReport Length: {len(report)} characters")
print(f"All Checks Passed: {gate_status['all_passed']}")
print(f"Failed Checks: {[k for k, v in gate_status.items() if k != 'all_passed' and not v]}")

print("\n" + "=" * 70)
if gate_status['all_passed']:
    print("✅ RELEASE GATE: PASS - Report is journal-submission-ready")
else:
    print("❌ RELEASE GATE: FAIL - Report needs additional repair")
print("=" * 70)

# Print detailed check status
print("\nDetailed Check Status:")
for check, passed in gate_status.items():
    if check != 'all_passed':
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {check:.<45} {status}")
