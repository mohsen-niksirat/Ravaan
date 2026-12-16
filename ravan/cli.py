"""CLI diagnostics: language, caret, layout conversion."""

from __future__ import annotations

import argparse
import sys
import time


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:  # noqa: BLE001
            pass

    parser = argparse.ArgumentParser(prog="ravan-cli", description="Ravan diagnostics")
    parser.add_argument("--version", action="store_true", help="Print version and exit")
    parser.add_argument("--check-updates", action="store_true", help="Check for newer versions on GitHub")
    sub = parser.add_subparsers(dest="cmd", required=False)


    sub.add_parser("lang", help="Print current keyboard language")
    sub.add_parser("caret", help="Print caret / cursor position")
    p_convert = sub.add_parser("convert", help="Convert a word EN↔FA layout")
    p_convert.add_argument("word")
    p_predict = sub.add_parser("predict", help="Show prediction candidates")
    p_predict.add_argument("prefix")
    p_predict.add_argument("-n", type=int, default=5)
    p_hook = sub.add_parser("hook", help="Print raw keyboard hook events (Ctrl+C to stop)")
    p_hook.add_argument("-t", "--seconds", type=float, default=10.0)
    p_inject = sub.add_parser("inject", help="Inject text into the focused field (diagnostic)")
    p_inject.add_argument("text")
    p_num = sub.add_parser("num", help="Convert digits between Persian and English")
    p_num.add_argument("text")
    p_norm = sub.add_parser("norm", help="Normalize Persian text (Arabic chars, ZWNJ, punctuation)")
    p_norm.add_argument("text")
    p_norm.add_argument("--digits", choices=["fa", "en", "keep"], default="keep")
    p_jalali = sub.add_parser("jalali", help="Show current or converted Jalali (Shamsi) date")
    p_jalali.add_argument("date", nargs="?", default=None, help="Gregorian date (YYYY-MM-DD) or empty for today")
    p_calc = sub.add_parser("calc", help="Evaluate a math expression (supports Persian digits)")
    p_calc.add_argument("expr", help="Mathematical expression e.g. '1200*1.09' or '۱۲*۵'")
    p_dict = sub.add_parser("dict", help="Manage user custom dictionary")
    p_dict.add_argument("action", choices=["list", "add", "remove"])
    p_dict.add_argument("word", nargs="?", default="")
    p_words = sub.add_parser("words", help="Convert number to Persian words or format thousands")
    p_words.add_argument("number", help="Number to convert e.g. 1250000 or ۱۲۵۰۰۰۰")
    p_words.add_argument("--toman", action="store_true", help="Convert Rial to Toman words (divide by 10)")
    p_words.add_argument("--sep", action="store_true", help="Format with thousands separators")
    p_ignore = sub.add_parser("ignore", help="Manage ignored words (never autocorrected)")
    p_ignore.add_argument("action", choices=["list", "add", "remove"])
    p_ignore.add_argument("word", nargs="?", default="")
    sub.add_parser("bench", help="Run prediction benchmark and measure latency/accuracy")
    p_learn = sub.add_parser("learn", help="Manage learned model profile (stats, export, import)")
    p_learn.add_argument("action", choices=["stats", "export", "import"])
    p_learn.add_argument("path", nargs="?", default="")
    p_learn.add_argument("--overwrite", action="store_true", help="Overwrite existing model on import")
    p_export = sub.add_parser("export", help="Export all user data to a ZIP archive")
    p_export.add_argument("path", nargs="?", default="", help="Destination ZIP file path")
    p_import = sub.add_parser("import", help="Import user data from a ZIP archive")
    p_import.add_argument("path", help="Source ZIP archive path")
    p_import.add_argument("--merge", action="store_true", help="Merge dictionaries and snippets")
    sub.add_parser("selftest", help="Run comprehensive in-app diagnostics and health checks")
    p_soak = sub.add_parser("soak", help="Run memory and latency soak test")
    p_soak.add_argument("-d", "--duration", type=float, default=600.0, help="Duration in seconds (default: 600)")
    p_soak.add_argument("-k", "--keystrokes", type=int, default=10000, help="Max keystrokes (default: 10000)")
    p_translit = sub.add_parser("translit", help="Transliterate Finglish words to Persian script")
    p_translit.add_argument("text", nargs="+", help="Finglish text to transliterate")
    p_translit.add_argument("--google", action="store_true", help="Use hybrid Google Input Tools + offline engine")
    p_pack = sub.add_parser("pack", help="Export or import snippet packages (.ravaanpack)")
    p_pack.add_argument("action", choices=["export", "import"])
    p_pack.add_argument("path", help="Path to .ravaanpack file")
    p_pack.add_argument("--title", default="Ravaan Snippets")
    p_pack.add_argument("--author", default="")
    p_pack.add_argument("--replace", action="store_true", help="Replace existing snippets on trigger collision")
    p_grammar = sub.add_parser("grammar", help="Check and fix Persian grammar, prepositions, and tanween")
    p_grammar.add_argument("text", help="Text to inspect or correct")
    p_grammar.add_argument("--fix", action="store_true", help="Output corrected text directly")
    p_emoji = sub.add_parser("emoji", help="Search bilingual Persian/English emojis and symbols")
    p_emoji.add_argument("query", help="Emoji keyword e.g. 'تیک' or 'rocket'")
    p_thes = sub.add_parser("thesaurus", help="Lookup Persian synonyms, homophones, or harakat variants")
    p_thes.add_argument("text", help="Word or sentence to inspect")
    p_thes.add_argument("--homophones", action="store_true", help="Check and fix homophones in text")
    p_paste = sub.add_parser("paste", help="Transform text with Advanced Paste offline modes")
    p_paste.add_argument("text", help="Input text to transform")
    p_paste.add_argument("--mode", default="clean_fa", help="Paste mode (clean_fa, tsv_to_markdown, tsv_to_json, etc.)")
    p_ocr = sub.add_parser("ocr", help="Extract and normalize Persian/English text from an image file")
    p_ocr.add_argument("path", help="Image file path")

    args = parser.parse_args(argv)
    from ravan.core.config import load_config
    from ravan.core.network import set_offline

    set_offline(load_config().strict_offline)
    if args.version or args.check_updates:
        if args.version:
            from ravan import __version__

            print(__version__)

        if args.check_updates:
            from ravan.core.updater import check_for_updates

            res = check_for_updates()
            if res.get("error"):
                print(f"Error checking updates: {res['error']}", file=sys.stderr)
                return 1
            if res["has_update"]:
                print(f"Update available: v{res['latest_version']} (current: v{res['current_version']})")
                print(f"Download: {res['release_url']}")
            else:
                print(f"Ravaan is up to date (version {res['current_version']}).")
        return 0

    if not args.cmd:
        parser.print_help()
        return 0

    if sys.platform != "win32" and args.cmd in {"lang", "caret", "hook"}:
        print("This command requires Windows.", file=sys.stderr)
        return 1


    if args.cmd == "lang":
        from ravan.platform.lang import current_language, language_label

        info = current_language()
        if info is None:
            print("No foreground window / language")
            return 1
        print(f"{language_label(info)}  tag={info.tag}  name={info.name}  hkl={info.hkl:#x}")
        return 0

    if args.cmd == "caret":
        from ravan.platform.caret import get_caret_rect

        r = get_caret_rect()
        print(f"x={r.x} y={r.y} w={r.width} h={r.height}")
        return 0

    if args.cmd == "convert":
        from ravan.core.layout import LayoutMapper

        mapper = LayoutMapper()
        out = mapper.convert_word(args.word)
        print(out if out is not None else "(unconvertible)")
        return 0

    if args.cmd == "predict":
        from ravan.core.config import Config
        from ravan.core.predictor import DictPredictor

        pred = DictPredictor.from_config(Config())
        for c in pred.predict(args.prefix, "", args.n):
            print(f"{c.score:.4f}  {c.kind.name:12}  {c.text}")
        return 0

    if args.cmd == "hook":
        from ravan.platform.hook import KeyboardHook

        print(f"Listening for {args.seconds}s…")
        hook = KeyboardHook()
        hook.start()
        end = time.monotonic() + args.seconds
        try:
            while time.monotonic() < end:
                try:
                    ev = hook.events.get(timeout=0.2)
                except Exception:
                    continue
                if ev.is_key_down:
                    print(f"vk={ev.vk_code} scan={ev.scan_code} flags={ev.flags}")
        finally:
            hook.stop()
        return 0

    if args.cmd == "inject":
        from ravan.platform.inject import inject_text

        inject_text(args.text)
        print(f"Injected {len(args.text)} chars into the focused field")
        return 0

    if args.cmd == "num":
        from ravan.core.normalizer import toggle_digits

        print(toggle_digits(args.text))
        return 0

    if args.cmd == "norm":
        from ravan.core.normalizer import normalize_persian

        print(normalize_persian(args.text, digits=args.digits))
        return 0

    if args.cmd == "jalali":
        from datetime import date

        from ravan.core.jalali import JalaliDate, current_time_str

        if args.date:
            parts = [int(p) for p in args.date.replace("/", "-").split("-")]
            if len(parts) == 3:
                g = date(parts[0], parts[1], parts[2])
                j = JalaliDate.from_gregorian(g)
            else:
                print("Invalid date format. Use YYYY-MM-DD or YYYY/MM/DD", file=sys.stderr)
                return 1
        else:
            j = JalaliDate.today()

        print(f"Jalali ISO:      {j.isoformat_fa()} ({j.isoformat()})")
        print(f"Persian text:    {j.format_persian(include_weekday=False)}")
        print(f"With weekday:    {j.format_persian(include_weekday=True)}")
        if not args.date:
            print(f"Current time:    {current_time_str(persian_digits=True)} ({current_time_str(persian_digits=False)})")
        return 0

    if args.cmd == "calc":
        from ravan.core.calc import calculate

        calc_res = calculate(args.expr)
        if calc_res is not None:
            print(calc_res)
            return 0
        else:
            print("Error: Invalid mathematical expression", file=sys.stderr)
            return 1

    if args.cmd == "dict":
        from ravan.core.user_dict import add_user_word, load_user_words, remove_user_word

        if args.action == "list":
            words = load_user_words()
            if not words:
                print("User custom dictionary is empty.")
            else:
                for w in words:
                    print(w)
            return 0
        elif args.action == "add":
            if not args.word:
                print("Error: Specify a word to add.", file=sys.stderr)
                return 1
            if add_user_word(args.word):
                print(f"Added {args.word!r} to user custom dictionary.")
                return 0
            return 1
        elif args.action == "remove":
            if not args.word:
                print("Error: Specify a word to remove.", file=sys.stderr)
                return 1
            if remove_user_word(args.word):
                print(f"Removed {args.word!r} from user custom dictionary.")
                return 0
            else:
                print(f"Word {args.word!r} not found in user dictionary.")
                return 1

    if args.cmd == "words":
        from ravan.core.num2words import format_thousands, num_to_persian_words, to_toman_words

        if args.sep:
            print(format_thousands(args.number, persian_digits=True))
            return 0
        if args.toman:
            print(to_toman_words(args.number))
            return 0
        print(num_to_persian_words(args.number))
        return 0

    if args.cmd == "ignore":
        from ravan.core.config import save_config

        cfg = load_config()
        if args.action == "list":
            if not cfg.ignored_words:
                print("No ignored words configured.")
            else:
                for w in cfg.ignored_words:
                    print(w)
            return 0
        elif args.action == "add":
            target = args.word.strip()
            if not target:
                print("Error: Specify a word to ignore.", file=sys.stderr)
                return 1
            if cfg.is_word_ignored(target):
                print(f"Word {target!r} is already ignored.")
                return 0
            cfg.ignored_words.append(target)
            save_config(cfg)
            print(f"Added {target!r} to ignored words.")
            return 0
        elif args.action == "remove":
            target = args.word.strip()
            if not target:
                print("Error: Specify a word to remove.", file=sys.stderr)
                return 1
            low = target.lower()
            remaining = [w for w in cfg.ignored_words if w.strip().lower() != low]
            if len(remaining) == len(cfg.ignored_words):
                print(f"Word {target!r} not found in ignored words.", file=sys.stderr)
                return 1
            cfg.ignored_words = remaining
            save_config(cfg)
            print(f"Removed {target!r} from ignored words.")
            return 0

    if args.cmd == "bench":
        from ravan.core.benchmark import run_prediction_benchmark

        print("Running prediction benchmark across held-out test fixtures...")
        bench_res = run_prediction_benchmark()
        print(bench_res.format_summary())
        return 0

    if args.cmd == "learn":
        from ravan.core.learning import UserLearningEngine

        engine = UserLearningEngine(auto_load=True)
        if args.action == "stats":
            print(f"Learned Words       : {len(engine.word_counts)}")
            print(f"Bigram Transitions  : {len(engine.transitions)}")
            print(f"Trigram Transitions : {len(engine.trigrams)}")
            print(f"Active App Profiles : {list(engine.app_word_counts.keys())}")
            return 0
        elif args.action == "export":
            target = args.path or "user_learning_export.json"
            engine.export_profile(target)
            print(f"Exported learned profile to {target}")
            return 0
        elif args.action == "import":
            if not args.path:
                print("Error: Specify a file path to import.", file=sys.stderr)
                return 1
            count = engine.import_profile(args.path, merge=not args.overwrite)
            engine.save()
            print(f"Imported {count} words and patterns from {args.path}")
            return 0

    if args.cmd == "export":
        from ravan.core.backup_zip import export_user_data

        target = export_user_data(args.path if args.path else None)
        print(f"Exported user data archive: {target}")
        return 0

    if args.cmd == "import":
        from ravan.core.backup_zip import import_user_data

        try:
            import_res = import_user_data(args.path, merge=args.merge)
            print(f"Import successful! Restored {len(import_res['restored_files'])} items:")
            for f in import_res["restored_files"]:
                print(f"  • {f}")
            print(f"Safety backup saved at: {import_res['backup_created']}")
            return 0
        except Exception as exc:
            print(f"Import failed: {exc}", file=sys.stderr)
            return 1

    if args.cmd == "selftest":
        from ravan.platform.selftest import format_selftest_report, run_selftest

        test_res = run_selftest()
        print(format_selftest_report(test_res))
        return 0 if test_res["all_passed"] else 1

    if args.cmd == "soak":
        from ravan.core.soak import format_soak_report, run_soak_test

        print(f"Starting soak test: {args.duration}s duration, up to {args.keystrokes:,} keystrokes...")
        summary = run_soak_test(duration_seconds=args.duration, max_keystrokes=args.keystrokes)
        print(format_soak_report(summary))
        return 0 if summary.passed else 1

    if args.cmd == "translit":
        full_text = " ".join(args.text)
        if getattr(args, "google", False):
            from ravan.core.online_predictor import hybrid_transliterate

            cands = hybrid_transliterate(full_text, use_google=True, limit=5)
            print(cands[0] if cands else full_text)
            return 0
        from ravan.core.translit import TranslitEngine

        t_engine = TranslitEngine()
        print(t_engine.transliterate_text(full_text))
        return 0

    if args.cmd == "pack":
        from ravan.core.package import cli_pack_handler

        return cli_pack_handler(args)

    if args.cmd == "grammar":
        from ravan.core.grammar import correct_persian_grammar, inspect_grammar

        if args.fix:
            print(correct_persian_grammar(args.text))
            return 0
        issues = inspect_grammar(args.text)
        if not issues:
            print("No grammar or preposition issues found.")
            return 0
        print(f"Found {len(issues)} issue(s):")
        for i, issue in enumerate(issues, 1):
            print(f"  {i}. [{issue.category}] {issue.description}")
        print("\nCorrected:")
        print(correct_persian_grammar(args.text))
        return 0

    if args.cmd == "emoji":
        from ravan.core.emoji_search import search_emoji

        for entry in search_emoji(args.query, limit=5):
            print(f"{entry.symbol}  :{entry.code_fa}: / :{entry.code_en}:")
        return 0

    if args.cmd == "thesaurus":
        from ravan.core.thesaurus import (
            apply_homophone_fixes,
            lookup_harakat_variants,
            lookup_synonyms,
        )

        if args.homophones:
            print(apply_homophone_fixes(args.text))
            return 0
        syns = lookup_synonyms(args.text)
        harakat = lookup_harakat_variants(args.text)
        if syns:
            print("Synonyms:", "، ".join(syns))
        if harakat:
            print("Harakat:", " | ".join(harakat))
        return 0 if (syns or harakat) else 1

    if args.cmd == "paste":
        from ravan.core.advanced_paste import transform_clipboard_content

        print(transform_clipboard_content(args.text, mode=args.mode))
        return 0

    if args.cmd == "ocr":
        from ravan.platform.ocr import extract_text_from_image

        print(extract_text_from_image(args.path))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
