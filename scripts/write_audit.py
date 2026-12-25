#!/usr/bin/env python3
"""Manual audit notes, written case-by-case after reading each downstream's
representative-version declarations (audit_draw.py output, 2026-12-24).
Single annotator. agree = index class matches representative-version
require declarations."""
import json
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

NOTES = [
 "dev-master requires zend-diactoros 1.*.* only; laminas-diactoros absent from every field. Old-only confirmed; pre-Laminas rename pin.",
 "v1.0 requires yii2-swiftmailer ~2.0.0 only; yii2-symfonymailer absent. Old-only confirmed.",
 "dev-master requires zend-inputfilter 2.5.* only; laminas-inputfilter absent. Old-only confirmed.",
 "1.0.1 requires composer-installer * (unbounded) only; composer-plugin absent. Old-only confirmed despite wildcard constraint.",
 "2.5.0 requires zend-form 2.* only; laminas-form absent. Old-only confirmed.",
 "v0.6.0 requires php-http/message-factory ^1.0 only; psr/http-factory absent. Old-only confirmed; PSR successor not adopted.",
 "v0.1 requires zend-eventmanager 2.* only; laminas-eventmanager absent. Old-only confirmed.",
 "1.1.0 requires zend-paginator ^2.6 only; laminas-paginator absent. Old-only confirmed.",
 "dev-master requires zend-filter 2.2.* only; laminas-filter absent. Old-only confirmed.",
 "dev-master requires zfcampus/zf-rpc ~1.0 only; laminas-api-tools successor absent. Old-only confirmed.",
 "dev-master requires vierbergenlars/php-semver 3.0.* only; composer/semver absent. Old-only confirmed.",
 "1.1.4 requires jenssegers/mongodb ^3.6 only; mongodb/laravel-mongodb absent. Old-only confirmed.",
 "Version 11 requires tightenco/collect * only; illuminate/collections absent. Old-only confirmed.",
 "0.0.5 requires http-interop/http-server-middleware ^1.0.0 only; psr successor absent. Old-only confirmed.",
 "v1.0 requires zend-diactoros ^1.3 only; laminas-diactoros absent. Old-only confirmed.",
 "dev-main requires web-token/jwt-checker >=1.0 <3.0 only; jwt-library absent. Old-only confirmed.",
 "v0.2.4 requires zend-feed 2.2.* only; laminas-feed absent. Old-only confirmed.",
 "dev-master requires tightenco/collect ^5.6 only; illuminate/collections absent. Old-only confirmed.",
 "v3.5.4 requires sendinblue/api-v3-sdk ^7.4.4 only; getbrevo/brevo-php absent. Old-only confirmed; vendor rebrand not followed.",
 "v0.3.0 requires php-http/message-factory ^1.0 only; psr/http-factory absent. Old-only confirmed.",
 "v1.1.0 requires tightenco/collect ^5.4 only; illuminate/collections absent. Old-only confirmed.",
 "0.6.4 requires sensio/generator-bundle ^3.0 only; symfony/maker-bundle absent. Old-only confirmed.",
 "dev-master requires zend-expressive 2.0.3 (exact) only; mezzio absent. Old-only confirmed.",
 "dev-master requires silex/silex ~2.0 only; symfony/flex absent (and is a weak successor semantically). Old-only confirmed.",
 "1.2 requires tightenco/collect ^6.0 only; illuminate/collections absent. Old-only confirmed.",
 "dev-master requires maximebf/debugbar 1.* only; php-debugbar successor absent. Old-only confirmed.",
 "0.1.0 requires typo3/neos 2.x only; neos/neos absent. Old-only confirmed.",
 "v1.0.0 requires drupal-scaffold ^2.5 only; drupal/core-composer-scaffold absent. Old-only confirmed.",
 "2.0.22 requires zend-permissions-acl 2.5.* only; laminas successor absent. Old-only confirmed.",
 "3.0.0 requires zend-form 2.11 only; laminas-form absent. Old-only confirmed.",
 "2.6.0 requires zend-view ^2.8.1 only; laminas-view absent. Old-only confirmed.",
 "dev-master requires zend-validator 2.1.x only; laminas-validator absent. Old-only confirmed.",
 "1.2.10 requires php-http/message-factory ^v1.0 only; psr/http-factory absent. Old-only confirmed.",
 "1.0.6 requires yii2-swiftmailer * only; yii2-symfonymailer absent. Old-only confirmed.",
 "0.6.0 requires zend-stratigility 2.* only; laminas-stratigility absent. Old-only confirmed.",
 "dev-master requires zend-modulemanager 2.3.* only; laminas successor absent. Old-only confirmed.",
 "v0.3.1 requires jwt-signature-algorithm-ecdsa ^2.1 only; jwt-library absent. Old-only confirmed.",
 "dev-master requires sensio/buzz-bundle dev-master only; symfony/flex absent and semantically unrelated successor. Old-only confirmed.",
 "v0.5.0 requires zend-http ~2.2 only; laminas-http absent. Old-only confirmed.",
 "dev-master requires symfony/debug ^4.2 only; symfony/error-handler absent. Old-only confirmed.",
 "v2.0.23 requires both jeremeamia/superclosure * and opis/closure ^3.6@dev. Co-declared confirmed; genuine transition state.",
 "dev-master requires both leafo/scssphp ^0.8 and scssphp/scssphp ^1.12. Co-declared confirmed across the rename.",
 "2.4.6 requires both container-interop ^1.2 and psr/container ^1.0. Co-declared confirmed; PSR transition.",
 "1.0.1 requires both symfony/lts ^4@dev and symfony/flex ^1.0. Co-declared confirmed.",
 "dev-master requires both react/http-client 0.* and react/http 0.*. Co-declared confirmed.",
 "1.2 requires both symfony/lts ^3 and symfony/flex ^1.0. Co-declared confirmed.",
 "dev-master requires both craft-eagerbeaver ^1.0.4 and craftcms/cms ^3.0.0. Co-declared confirmed; replacement is the host CMS, not a like-for-like successor.",
 "1.0.0 requires both container-interop ^1.2 and psr/container ^1.0. Co-declared confirmed.",
 "1.0.27 requires both craft-eagerbeaver ^1.0.3 and craftcms/cms ^3.0.10.3. Co-declared confirmed.",
 "v2.0.2 requires both graham-campbell/throttle ^5.0 and laravel/framework ~5.1. Co-declared confirmed; replacement is the framework itself.",
 "v1.0.1 requires illuminate/support ^12.0||^13.0 only; tekton/support absent. New-only confirmed; modern Laravel adopter, likely never used old.",
 "v1.1.2 requires guzzlehttp/guzzle ^7.3 only; davidhirtz/yii2-curl absent. New-only confirmed.",
 "v8.0.1 requires illuminate/database >=8.0 only; astrotomic cachable-attributes absent. New-only confirmed.",
 "v1.3.0 requires psr/http-factory ^1.0 only; http-interop/http-factory absent. New-only confirmed; PSR-native.",
 "dev-master requires guzzle ^7.0 only; bulton-fr/call-curl absent. New-only confirmed.",
 "dev-master requires guzzle ~5.0 only; jolicht/apigility-client absent. New-only confirmed, though guzzle constraint is old.",
 "v1.0.0 requires laravel/framework ^13.0 only; healthengine/laravel-chronos absent. New-only confirmed; new adopter.",
 "v1.2.0 requires illuminate/support ^12.0||^13.0 only; graham-campbell/passwd absent. New-only confirmed.",
 "v0.3.0 requires illuminate/support ~4.0 only; dragon-code/support absent. New-only confirmed.",
 "dev-master requires doctrine/dbal 2.4.* only; solophp/query-builder absent. New-only confirmed.",
]

def main():
    cases = json.loads((ROOT / "data/audit_cases.json").read_text())
    assert len(cases) == len(NOTES) == 60
    for case, note in zip(cases, NOTES):
        req = case["declarations"]["require"]
        expected = {"old_only": (True, False), "co_declared": (True, True),
                    "new_only": (False, True)}[case["edge_class"]]
        case["manual_note"] = note
        case["agree"] = (req["old"], req["new"]) == expected
    summary = {"n": len(cases),
               "by_class": dict(Counter(c["edge_class"] for c in cases)),
               "agree": sum(c["agree"] for c in cases),
               "seed": 8202, "annotators": 1}
    (ROOT / "data/manual_audit.json").write_text(
        json.dumps({"summary": summary, "cases": cases}, indent=1))
    print(summary)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
