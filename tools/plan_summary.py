#!/usr/bin/env python3
"""Shared A-stage summary contract and draft renderer. Does not provide human approval."""
import argparse
import hashlib
import json
from datetime import date
from pathlib import Path

SCHEMA = json.loads((Path(__file__).with_name('plan-summary-schema.json')).read_text(encoding='utf-8'))
SUMMARY_FILE = SCHEMA['filename']
FIELDS = SCHEMA['fields'] + [SCHEMA['pending_field']]


def clean(value):
    if not isinstance(value, str):
        raise ValueError('摘要欄位必須是文字。')
    return value.replace('\r\n', '\n').replace('\r', '\n').strip()


def payload(raw):
    if not isinstance(raw, dict) or raw.get('schema_version') != 1 or raw.get('kind') != SCHEMA['kind']:
        raise ValueError('不是本工作包的 A 階段整合摘要 JSON。')
    result = {'schema_version': 1, 'kind': SCHEMA['kind']}
    for key in ['project', 'version', 'owner']:
        result[key] = clean(raw.get(key, ''))
        if not result[key] or result[key] in ['〔填寫〕', '待填', 'TODO']:
            raise ValueError('請由 Cowork 補齊摘要基本資料：' + key)
    source = raw.get('summary')
    if not isinstance(source, dict):
        raise ValueError('缺少五項 summary 內容。')
    result['summary'] = {}
    for field in FIELDS:
        value = clean(source.get(field['id'], ''))
        if field['id'] == 'pending_decisions' and not value:
            value = '無'
        if not value or value in ['〔填寫〕', '待填', 'TODO']:
            raise ValueError('請補齊：' + field['title'])
        result['summary'][field['id']] = value
    return result


def content_hash(data):
    return hashlib.sha256(json.dumps(payload(data), ensure_ascii=False, separators=(',', ':')).encode('utf-8')).hexdigest()


def normalize(raw, require_review=False, version=None):
    result = payload(raw)
    if version is not None and result['version'] != version:
        raise ValueError('摘要版本與本次送審版本不同，請團隊核對正確版本。')
    review = raw.get('team_review', {})
    if not isinstance(review, dict) or review.get('status', 'pending') not in ['pending', 'checked']:
        raise ValueError('團隊核對狀態不正確。')
    checked = review.get('status') == 'checked'
    result['team_review'] = {'status': 'pending', 'reviewer': '', 'reviewed_at': '', 'content_sha256': ''}
    if checked:
        person = clean(review.get('reviewer', ''))
        when = clean(review.get('reviewed_at', ''))
        if not person or len(when) != 10:
            raise ValueError('已核對摘要須附團隊核對人與日期。')
        try:
            date.fromisoformat(when)
        except ValueError:
            raise ValueError('團隊核對日期格式應為 YYYY-MM-DD。')
        if review.get('content_sha256') != content_hash(result):
            raise ValueError('摘要內容已變更，請團隊重新核對並匯出 JSON。')
        result['team_review'] = {'status': 'checked', 'reviewer': person, 'reviewed_at': when,
                                 'content_sha256': review['content_sha256']}
    elif require_review:
        raise ValueError('A 階段摘要尚待團隊核對；請先匯入表單、核對五項內容並下載送審 JSON。')
    return result


def markdown(raw):
    data = normalize(raw)
    review = data['team_review']
    lines = ['# ' + SCHEMA['title'], '',
             '教材／專案：' + data['project'], '提交版本：' + data['version'], '整合製作者：' + data['owner'], '',
             '本摘要說明整合後的教學與網站規劃；A 階段功能為預計需求。', '']
    for i, field in enumerate(FIELDS, 1):
        lines += ['## ' + str(i) + '. ' + field['title'], '', data['summary'][field['id']], '']
    lines += ['## 團隊核對', '', '核對狀態：' + ('已核對，可送審' if review['status'] == 'checked' else '待團隊核對'),
              '核對人／日期：' + (review['reviewer'] + '／' + review['reviewed_at'] if review['status'] == 'checked' else '尚未核對'), '',
              '團隊核對僅確認整合摘要，正式規劃核定仍由審核者回覆；不自動啟動 B。', '']
    return '\n'.join(lines)


def validate_snapshot(base, version=None, require_review=True):
    p = base / SUMMARY_FILE
    if not p.is_file():
        raise ValueError('缺少 ' + SUMMARY_FILE + '；請依新版 A 指令產生五項摘要並交團隊核對。')
    data = normalize(json.loads(p.read_text(encoding='utf-8')), require_review=require_review, version=version)
    md = base / '規劃摘要.md'
    if not md.is_file() or md.read_bytes() != markdown(data).encode('utf-8'):
        raise ValueError('規劃摘要.md 與核對後 JSON 不一致，請執行 tools/plan_summary.py --project 重新產生。')
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', required=True)
    args = ap.parse_args()
    try:
        base = Path(args.project).expanduser().resolve() / 'work/規劃成果'
        data = normalize(json.loads((base / SUMMARY_FILE).read_text(encoding='utf-8')))
        (base / SUMMARY_FILE).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        (base / '規劃摘要.md').write_text(markdown(data), encoding='utf-8')
        print(json.dumps({'summary': str(base / '規劃摘要.md'), 'team_status': data['team_review']['status'],
                          'next_action': '團隊核對後送審' if data['team_review']['status'] == 'pending' else '核對其餘規劃附件後打包送審',
                          'approval': '正式規劃審核尚未因此通過'}, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError) as e:
        ap.error(str(e))


if __name__ == '__main__':
    main()
