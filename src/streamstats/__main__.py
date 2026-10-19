import argparse
import json
import logging
import sys
from pathlib import Path

from streamstats.analysis import EventAnalyzer
from streamstats.errors import CLIConfigError, StreamStatsError, UnsupportedFormatError
from streamstats.parsers import read_csv_file, read_jsonl_file
from streamstats.report import create_report


def main():
    parser = argparse.ArgumentParser(description = "file_reader")

    parser.add_argument('action', type = str, help = 'analyze')

    parser.add_argument(
        'paths', type = str,
        nargs = '+',
        help = 'path or paths to file of files'
    )

    parser.add_argument(
        '--format',
        dest = 'format_type',
        type = str,
        required = True,
        help = 'file(s) format'
    )

    parser.add_argument(
        '--output',
        dest = 'output_type',
        type = str,
        required = False,
        help = 'output file name (REPORT.json)'
    )

    parser.add_argument(
        '--skip-invalid',
        dest = 'skip',
        action = 'store_true',
        help = 'skip invalid line'
    )


    args = parser.parse_args()

    try:

        if args.action != 'analyze':
            raise CLIConfigError(f"Неизвестное действие: {args.action}")

        logging.basicConfig(
            level = logging.WARNING,
            format = "%(levelname)s | %(name)s | %(message)s"
        )

        skip_invalid = args.skip
        analyzer = EventAnalyzer()

        if args.action == 'analyze':
            for path_str in args.paths:
                path = Path(path_str)

                if args.format_type == 'csv':
                    events_generator = read_csv_file(
                        path,
                        skip_invalid,
                        analyzer = analyzer
                    )

                elif args.format_type == 'jsonl':
                    events_generator = read_jsonl_file(
                        path,
                        skip_invalid,
                        analyzer=analyzer
                    )

                else:
                    raise UnsupportedFormatError(
                        f"Формат {args.format_type} не поддерживается"
                    )

                for event in events_generator:
                    analyzer.update(event)

            return 0

        report_data = create_report(analyzer)

        if args.output_type:
            output_path = Path(args.output_type)
            with output_path.open('w', encoding='utf-8') as f:
                json.dump(report_data, f, ensure_ascii=False, indent=4)

        else:
            sys.stdout.write(
                json.dumps(
                    report_data,
                    ensure_ascii = False,
                    indent=4) + '\n')


        return 0


    except StreamStatsError as e:
        sys.stderr.write(f"Ошибка конфигурации или формата: {e}\n")
        return 2

    except Exception as e:
        sys.stderr.write(f"Критическая ошибка: {e}\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
