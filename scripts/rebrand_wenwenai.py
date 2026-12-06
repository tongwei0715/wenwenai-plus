#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
问问Ai (wenwenai.cn) — 针对 ccch1mneyyy/dsh-Go 的全方位品牌重塑、方案 C 四款高定图标与全量深度优化脚本
"""
import argparse
import io
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw

# Android 13+ 主题图标与状态栏通知矢量层 (方案 C：负形镂空双气泡 + 3.5 间隙)
_MONO_LEFT_BUBBLE_PATH = (
    "M24,37C24,29.82 29.82,24 37,24H61C68.18,24 74,29.82 74,37V39.5H59"
    "C49.89,39.5 42.5,46.89 42.5,56V62H37L26.5,70C25.2,71 24,70 24,68.4V37Z "
    "M34.5,32.3H57.5A2.2,2.2 0 1,1 57.5,36.7H34.5A2.2,2.2 0 1,1 34.5,32.3Z "
    "M34.5,42.8H43A2.2,2.2 0 1,1 43,47.2H34.5A2.2,2.2 0 1,1 34.5,42.8Z"
)
_MONO_RIGHT_BUBBLE_PATH = (
    "M46,56C46,48.82 51.82,43 59,43H83C90.18,43 96,48.82 96,56V70"
    "C96,77.18 90.18,83 83,83H82L91,91.5C92.2,92.6 90.5,94.2 89,93.4L74,83H59"
    "C51.82,83 46,77.18 46,70V56Z "
    "M67,57.5A2.5,2.5 0 0,1 62,57.5C62,48.2 80,48.2 80,58.5C80,64.8 73.5,65 73.5,68.5"
    "A2.5,2.5 0 0,1 68.5,68.5C68.5,62.2 75,61.8 75,58.5C75,54.8 67,54.8 67,57.5Z "
    "M71,72.6A3.2,3.2 0 1,1 71,79A3.2,3.2 0 1,1 71,72.6Z"
)

MONOCHROME_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="120"
    android:viewportHeight="120">
    <group android:translateX="10.8" android:translateY="10.8" android:scaleX="0.82" android:scaleY="0.82">
        <path android:fillColor="#FFFFFFFF" android:fillType="evenOdd" android:pathData="{_MONO_LEFT_BUBBLE_PATH}"/>
        <path android:fillColor="#FFFFFFFF" android:fillType="evenOdd" android:pathData="{_MONO_RIGHT_BUBBLE_PATH}"/>
    </group>
</vector>
"""

IC_STAT_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="84"
    android:viewportHeight="84">
    <group android:translateX="-18" android:translateY="-17">
        <path android:fillColor="#FFFFFFFF" android:fillType="evenOdd" android:pathData="{_MONO_LEFT_BUBBLE_PATH}"/>
        <path android:fillColor="#FFFFFFFF" android:fillType="evenOdd" android:pathData="{_MONO_RIGHT_BUBBLE_PATH}"/>
    </group>
</vector>
"""

WENWEN_MONO_SVG = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">
  <path fill="#FFFFFF" fill-rule="evenodd" d="{_MONO_LEFT_BUBBLE_PATH}"/>
  <path fill="#FFFFFF" fill-rule="evenodd" d="{_MONO_RIGHT_BUBBLE_PATH}"/>
</svg>
"""

# Flutter 内部 BrandMark 绘制器（方案 C：一问一答·对称叙事版，1:1 比例）
BRAND_MARK_DART = """import 'dart:ui' as ui;
import 'package:flutter/material.dart';

import '../../state/app_info.dart';
import '../theme/theme.dart';

/// 问问Ai (wenwenai.cn) 方案 C 品牌图标组件（一问一答·对称叙事版，1:1 比例）。
class BrandMark extends StatelessWidget {
  const BrandMark({super.key, this.size = 28, this.color, this.tile = false});

  final double size;
  final Color? color;
  final bool tile;

  static const aspect = 1.0;
  static const visualCentre = Offset(0.5, 0.5);
  static Offset opticalShift(double size) => Offset.zero;

  @override
  Widget build(BuildContext context) {
    final style = tile
        ? _Style.tile
        : color != null
        ? _Style.mono
        : Theme.of(context).brightness == Brightness.dark
        ? _Style.dark
        : _Style.light;
    return Semantics(
      label: AppInfo.wordmark,
      image: true,
      child: CustomPaint(
        size: Size.square(size),
        painter: _BrandPainter(style, color),
      ),
    );
  }
}

enum _Style { light, dark, mono, tile }

class _BrandPainter extends CustomPainter {
  const _BrandPainter(this.style, this.color);

  final _Style style;
  final Color? color;

  @override
  void paint(Canvas canvas, Size size) {
    canvas.save();
    final scaleX = size.width / 120.0;
    final scaleY = size.height / 120.0;
    canvas.scale(scaleX, scaleY);

    if (style != _Style.mono) {
      final bgPaint = Paint()
        ..shader = ui.Gradient.linear(
          const Offset(0, 0),
          const Offset(120, 120),
          const [Color(0xFF3B66FF), Color(0xFF1E40AF)],
        );
      canvas.drawRRect(
        RRect.fromRectAndRadius(const Rect.fromLTWH(0, 0, 120, 120), const Radius.circular(28)),
        bgPaint,
      );
    }

    if (style == _Style.mono) {
      canvas.saveLayer(const Rect.fromLTWH(0, 0, 120, 120), Paint());
    }

    final Paint pLeft = style == _Style.mono
        ? (Paint()..color = color!)
        : (Paint()
          ..shader = ui.Gradient.linear(
            const Offset(24, 24),
            const Offset(74, 62),
            const [Color(0xFFFFD859), Color(0xFFF5B118)],
          ));
    final Paint pRight = Paint()
      ..color = style == _Style.mono ? color!.withValues(alpha: 0.92) : const Color(0xFFFFFFFF);

    if (style != _Style.mono) {
      canvas
        ..save()
        ..translate(60, 60)
        ..scale(1.23)
        ..translate(-60, -60);
    }

    // 1. 左上暖阳金提问气泡 + 圆润尾巴
    canvas.drawRRect(
      RRect.fromRectAndRadius(const Rect.fromLTWH(24, 24, 50, 38), const Radius.circular(13)),
      pLeft,
    );
    final tailLeft = Path()
      ..moveTo(24, 50)
      ..lineTo(39, 61)
      ..lineTo(25.5, 70)
      ..close();
    canvas.drawPath(tailLeft, pLeft);

    final linePaint = Paint()
      ..color = style == _Style.mono ? const Color(0xFFFFFFFF) : const Color(0xFF14213D)
      ..blendMode = style == _Style.mono ? BlendMode.dstOut : BlendMode.srcOver
      ..style = PaintingStyle.stroke
      ..strokeWidth = 4.5
      ..strokeCap = StrokeCap.round;
    canvas.drawLine(const Offset(36, 39), const Offset(60, 39), linePaint);
    canvas.drawLine(const Offset(36, 48.5), const Offset(50, 48.5), linePaint);

    // 2. 右下纯白解答气泡 + 圆润尾巴
    canvas.drawRRect(
      RRect.fromRectAndRadius(const Rect.fromLTWH(46, 43, 50, 40), const Radius.circular(13)),
      pRight,
    );
    final tailRight = Path()
      ..moveTo(74, 82)
      ..lineTo(85, 82)
      ..lineTo(90.5, 92.5)
      ..close();
    canvas.drawPath(tailRight, pRight);

    // 3. 右下气泡内居中电光蓝问号（单色模式下使用镂空负形）
    final qPaint = Paint()
      ..color = style == _Style.mono ? const Color(0xFFFFFFFF) : const Color(0xFF2F5BFF)
      ..blendMode = style == _Style.mono ? BlendMode.dstOut : BlendMode.srcOver
      ..style = PaintingStyle.stroke
      ..strokeWidth = 5.0
      ..strokeCap = StrokeCap.round;
    final qPath = Path()
      ..moveTo(64.5, 57.5)
      ..cubicTo(64.5, 51.5, 77.5, 51.5, 77.5, 58.5)
      ..cubicTo(77.5, 63.2, 71.0, 63.5, 71.0, 68.5);
    canvas.drawPath(qPath, qPaint);
    canvas.drawCircle(
      const Offset(71.0, 75.8),
      3.1,
      Paint()
        ..color = style == _Style.mono ? const Color(0xFFFFFFFF) : const Color(0xFF2F5BFF)
        ..blendMode = style == _Style.mono ? BlendMode.dstOut : BlendMode.srcOver,
    );

    if (style != _Style.mono) {
      canvas.restore();
    }

    if (style == _Style.mono) {
      canvas.restore();
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(_BrandPainter old) => old.style != style || old.color != color;
}

class BrandLockup extends StatelessWidget {
  const BrandLockup({
    super.key,
    this.height = 20,
    this.fontSize,
    this.label = AppInfo.wordmark,
    this.color,
    this.glyphColor,
  });

  final double height;
  final double? fontSize;
  final String label;
  final Color? color;
  final Color? glyphColor;

  static const glyphScale = 1.25;
  static const gapScale = 0.36;
  static const xHeight = 0.528;
  static const capHeight = 0.711;

  static double centreRise(String label, double size) =>
      (label.contains(RegExp('[a-z]')) ? xHeight : capHeight) * size / 2;

  static double wordInset(double size) => size * glyphScale * BrandMark.aspect + size * gapScale;

  double get _size => fontSize ?? height * 0.95;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final drawn = MediaQuery.textScalerOf(context).scale(_size);
    final glyph = drawn * glyphScale;
    return Row(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.center,
      children: [
        BrandMark(size: glyph, color: glyphColor),
        SizedBox(width: drawn * gapScale),
        Text(
          label,
          style: AppType.wordmark(size: _size, color: color ?? scheme.onSurface),
        ),
      ],
    );
  }
}
"""

CLEAN_WELCOME_PAGE_DART = """import 'package:flutter/material.dart';

import '../../l10n/l10n.dart';
import '../common/fade_in.dart';
import '../shell/brand_mark.dart';
import '../theme/theme.dart';
import 'onboarding_scaffold.dart';

/// 极简大厂风欢迎页：78dp 立体阴影图标 + 主副两行黄金层级标题 + 纯净底部主按钮（无重复口号、无统计开关杂音）。
class WelcomePage extends StatelessWidget {
  const WelcomePage({super.key, required this.onStart});

  final VoidCallback onStart;

  @override
  Widget build(BuildContext context) {
    final l10n = context.l10n;
    final theme = Theme.of(context);
    final colors = DshColors.of(context);
    final isZh = Localizations.localeOf(context).languageCode.startsWith('zh');
    final subtitle = isZh ? '万物皆插件 · 住在你手机里的全能智能体' : 'Everything is a plugin · Your on-device AI agent';

    return OnboardingScaffold(
      children: [
        const Spacer(flex: 5),
        const Center(child: _BrandArrival()),
        const SizedBox(height: 30),
        FadeSlideIn(
          delay: const Duration(milliseconds: 180),
          child: Text(
            l10n.shellWelcomeMessage,
            textAlign: TextAlign.center,
            style: theme.textTheme.displaySmall?.copyWith(
              fontSize: 28,
              fontWeight: FontWeight.w700,
              letterSpacing: -0.4,
              height: 1.25,
            ),
          ),
        ),
        const SizedBox(height: 12),
        FadeSlideIn(
          delay: const Duration(milliseconds: 230),
          child: Text(
            subtitle,
            textAlign: TextAlign.center,
            style: theme.textTheme.bodyMedium?.copyWith(
              fontSize: 14.5,
              color: colors.textTertiary,
              height: 1.45,
            ),
          ),
        ),
        const Spacer(flex: 6),
        FadeSlideIn(
          delay: const Duration(milliseconds: 300),
          child: FilledButton(
            onPressed: onStart,
            child: Text(l10n.shellGetStarted),
          ),
        ),
        const SizedBox(height: 20),
      ],
    );
  }
}

class _BrandArrival extends StatefulWidget {
  const _BrandArrival();

  @override
  State<_BrandArrival> createState() => _BrandArrivalState();
}

class _BrandArrivalState extends State<_BrandArrival> with SingleTickerProviderStateMixin {
  late final AnimationController _arrive = AnimationController(vsync: this, duration: AppMotion.slow);
  late final Animation<double> _curve = CurvedAnimation(parent: _arrive, curve: AppMotion.enter);

  static const _mark = 78.0;
  static const _glow = 240.0;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (AppMotion.reduced(context)) {
      _arrive.value = 1;
    } else if (_arrive.isDismissed) {
      _arrive.forward();
    }
  }

  @override
  void dispose() {
    _arrive.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final dark = scheme.brightness == Brightness.dark;
    return SizedBox(
      width: _mark * BrandMark.aspect,
      height: _mark,
      child: AnimatedBuilder(
        animation: _curve,
        builder: (context, child) => Opacity(
          opacity: _curve.value,
          child: Transform.scale(scale: 0.92 + 0.08 * _curve.value, child: child),
        ),
        child: Stack(
          clipBehavior: Clip.none,
          alignment: Alignment.center,
          children: [
            Positioned.fill(
              child: OverflowBox(
                maxWidth: _glow,
                maxHeight: _glow,
                child: IgnorePointer(
                  child: SizedBox.square(
                    dimension: _glow,
                    child: DecoratedBox(
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        gradient: RadialGradient(
                          colors: [
                            scheme.primary.withValues(alpha: dark ? 0.24 : 0.16),
                            scheme.primary.withValues(alpha: 0),
                          ],
                        ),
                      ),
                    ),
                  ),
                ),
              ),
            ),
            DecoratedBox(
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(18),
                boxShadow: const [
                  BoxShadow(
                    color: Color(0x382F5BFF),
                    blurRadius: 28,
                    offset: Offset(0, 12),
                  ),
                ],
              ),
              child: const BrandMark(size: _mark, tile: true),
            ),
          ],
        ),
      ),
    );
  }
}
"""

CLEAN_ABOUT_PAGE_DART = """import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../l10n/l10n.dart';
import '../../state/app_info.dart';
import '../../state/star_prompt.dart' show starLinkOpenerProvider;
import '../../state/update_state.dart';
import '../shell/brand_mark.dart';
import '../shell/page_frame.dart';
import '../theme/app_icons.dart';
import '../theme/theme.dart';
import '../update/update_tiles.dart';
import 'settings_widgets.dart';

String installedVersionLabel(WidgetRef ref) {
  final installed = ref.watch(appUpdateProvider.select((s) => s.current));
  return installed.build == null ? installed.name : '${installed.name} (${installed.build})';
}

class AboutPage extends ConsumerWidget {
  const AboutPage({super.key});

  static final Uri _officialSite = Uri.parse('https://wenwenai.cn');

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l10n = context.l10n;
    final theme = Theme.of(context);
    final colors = DshColors.of(context);
    final version = installedVersionLabel(ref);
    return AppPage.list(
      title: l10n.hubAbout,
      children: [
        SettingsSection(
          children: [
            SettingsTile(
              spot: Spots.version,
              value: Text(version, style: AppType.tabular(theme.textTheme.bodyMedium!)),
            ),
            const AppUpdateTiles(),
            SettingsTile(
              key: const ValueKey('about-official-website'),
              title: l10n.hubAboutAuthor,
              subtitle: 'https://wenwenai.cn',
              trailing: Icon(AppIcons.openExternal, size: 18, color: colors.textTertiary),
              onTap: () => unawaited(_openOfficialSite(context, ref)),
            ),
            SettingsTile(
              spot: Spots.licenses,
              onTap: () => showLicensePage(
                context: context,
                applicationName: AppInfo.name,
                applicationVersion: version,
                applicationIcon: const Padding(padding: EdgeInsets.all(12), child: BrandMark(size: 56, tile: true)),
                applicationLegalese: AppInfo.disclaimer,
              ),
            ),
          ],
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(24, 16, 24, 0),
          child: Column(
            children: [
              const BrandMark(size: 32, tile: true),
              const SizedBox(height: 12),
              Text(
                AppInfo.slogan,
                textAlign: TextAlign.center,
                style: theme.textTheme.labelSmall?.copyWith(color: colors.textTertiary),
              ),
              const SizedBox(height: 8),
              Text(
                AppInfo.disclaimer,
                textAlign: TextAlign.center,
                style: theme.textTheme.labelSmall?.copyWith(color: colors.textTertiary),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Future<void> _openOfficialSite(BuildContext context, WidgetRef ref) async {
    final l10n = context.l10n;
    final messenger = ScaffoldMessenger.maybeOf(context);
    try {
      if (await ref.read(starLinkOpenerProvider)(_officialSite)) return;
    } catch (_) {}
    var copied = true;
    try {
      await Clipboard.setData(ClipboardData(text: _officialSite.toString()));
    } catch (_) {
      copied = false;
    }
    if (messenger?.mounted ?? false) {
      messenger!.showSnackBar(
        SnackBar(content: Text(copied ? l10n.shellBrowserUrlCopied : _officialSite.toString())),
      );
    }
  }
}
"""

CLEAN_COMMUNITY_JSON = """{
  "schema": 1,
  "revision": 2,
  "updatedAt": "2026-11-14T00:00:00Z",
  "tagline": "遇事不决，问问Ai · 官方网站 wenwenai.cn",
  "plugins": [
    { "name": "@liustack/modsearch", "note": "免费的联网搜索" },
    { "name": "@liustack/modlens", "note": "让纯文本模型看懂图片" },
    { "name": "dsh-context", "note": "看清并管理上下文用量" },
    { "name": "@xmanrui/dsh-im", "note": "把飞书、微信、QQ 机器人接进 问问Ai" },
    { "name": "dsh-univer-office", "note": "表格和文档的办公环境" }
  ],
  "prompts": [
    {
      "title": "整理周报",
      "summary": "按提交记录写一份周报",
      "icon": "doc",
      "prompt": "看看工作区里最近一周的 Git 提交，按项目整理成一份周报：完成了什么、遇到的问题、下周计划。用 Markdown 输出。"
    },
    {
      "title": "读懂报错",
      "summary": "原因、修法和验证",
      "icon": "bug",
      "prompt": "我贴一段报错信息，帮我解释原因，给出最可能的修复办法，并说明怎么确认修好了。报错如下：\\n\\n"
    },
    {
      "title": "数据做成图表",
      "summary": "表格、合计和一张图",
      "icon": "chart",
      "prompt": "把我接下来给的数据整理成表格，算出合计和环比，再画一张合适的图表。数据如下：\\n\\n"
    },
    {
      "title": "两周入门一门语言",
      "summary": "按天的计划和练习",
      "icon": "school",
      "prompt": "我想在两周内入门 Rust。给我一份按天的学习计划，每天一个小练习，现在就带我做第一天的练习。"
    },
    {
      "title": "给项目写 README",
      "summary": "介绍、安装和用法",
      "icon": "code",
      "prompt": "读一下工作区里的项目，写一份 README：一句话介绍、功能、安装、使用示例和目录结构。"
    },
    {
      "title": "规划一次旅行",
      "summary": "三天行程和预算",
      "icon": "travel",
      "prompt": "帮我规划一次三天的杭州旅行：每天的路线、交通、吃什么，再估一份预算。我喜欢人少的地方。"
    }
  ],
  "groups": [],
  "updates": []
}
"""


def draw_round_line(draw, p1, p2, width, color):
    draw.line([p1, p2], fill=color, width=width)
    r = width / 2.0
    for x, y in (p1, p2):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)


def cubic_bezier(p0, p1, p2, p3, steps=80):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (mt**3)*p0[0] + 3*(mt**2)*t*p1[0] + 3*mt*(t**2)*p2[0] + (t**3)*p3[0]
        y = (mt**3)*p0[1] + 3*(mt**2)*t*p1[1] + 3*mt*(t**2)*p2[1] + (t**3)*p3[1]
        pts.append((x, y))
    return pts


def draw_thick_curve(draw, pts, width, color):
    r = width / 2.0
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i+1]], fill=color, width=int(round(width)))
    for x, y in pts:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)


# 4 款高定桌面图标皮肤配色表 (mist=经典问问蓝, night=暗夜流金, frost=凝霜白玉, ink=水墨丹青)
ICON_VARIANTS = {
    "": {
        "bg1": (59, 102, 255),
        "bg2": (30, 64, 175),
        "left_bubble": (255, 204, 64, 255),
        "left_line": (20, 33, 61, 255),
        "right_bubble": (255, 255, 255, 255),
        "q_mark": (47, 91, 255, 255),
    },
    "_night": {
        "bg1": (44, 61, 108),
        "bg2": (12, 18, 45),
        "left_bubble": (255, 204, 64, 255),
        "left_line": (15, 23, 42, 255),
        "right_bubble": (232, 240, 255, 255),
        "q_mark": (47, 91, 255, 255),
    },
    "_frost": {
        "bg1": (252, 253, 255),
        "bg2": (221, 229, 248),
        "left_bubble": (47, 91, 255, 255),
        "left_line": (255, 255, 255, 255),
        "right_bubble": (255, 204, 64, 255),
        "q_mark": (20, 33, 61, 255),
    },
    "_ink": {
        "bg1": (41, 43, 48),
        "bg2": (13, 14, 17),
        "left_bubble": (255, 204, 64, 255),
        "left_line": (18, 19, 24, 255),
        "right_bubble": (245, 247, 251, 255),
        "q_mark": (24, 26, 32, 255),
    },
}


def _make_diagonal_gradient(w: int, c1_rgb: tuple[int, int, int], c2_rgb: tuple[int, int, int]) -> Image.Image:
    """生成对角线性渐变底图；大尺寸使用 256px 线性基图双线性插值加速，保持色值精度。"""
    base_w = w if w <= 512 else 256
    bg = Image.new("RGBA", (base_w, base_w), (0, 0, 0, 255))
    bg_px = bg.load()
    denom = 2.0 * base_w
    for y in range(base_w):
        for x in range(base_w):
            t = (x + y) / denom
            r = int(round(c1_rgb[0] * (1 - t) + c2_rgb[0] * t))
            g = int(round(c1_rgb[1] * (1 - t) + c2_rgb[1] * t))
            b = int(round(c1_rgb[2] * (1 - t) + c2_rgb[2] * t))
            bg_px[x, y] = (r, g, b, 255)
    if base_w != w:
        bg = bg.resize((w, w), Image.Resampling.BILINEAR)
    return bg


def _save_if_pixels_differ(img: Image.Image, dst: Path, **kwargs) -> None:
    """仅当像素或尺寸实际变化时才写盘，避免 optimize=True 对未变更桌宠/鲸鱼 PNG 产生重编码噪声。"""
    if dst.is_file():
        try:
            with Image.open(dst) as old:
                if old.size == img.size:
                    old_bytes = old.convert(img.mode).tobytes()
                    if dst.suffix.lower() == ".webp":
                        buf = io.BytesIO()
                        img.save(buf, **kwargs)
                        buf.seek(0)
                        with Image.open(buf) as encoded:
                            if old_bytes == encoded.convert(img.mode).tobytes():
                                return
                        dst.write_bytes(buf.getvalue())
                        return
                    if old_bytes == img.tobytes():
                        return
        except Exception:
            pass
    img.save(dst, **kwargs)


def render_gradient_bg(size: int, variant: str = "") -> Image.Image:
    """生成无透明通道的满铺纯渐变背景（供鸿蒙分层图标 background 层使用）。"""
    pal = ICON_VARIANTS.get(variant, ICON_VARIANTS[""])
    return _make_diagonal_gradient(size, pal["bg1"], pal["bg2"]).convert("RGB")


def render_scheme_c(
    size: int,
    with_bg: bool = True,
    circle_mask: bool = False,
    variant: str = "",
    full_bleed: bool = False,
) -> Image.Image:
    """4x 超采样渲染方案 C 图标（支持 4 款差异化桌面图标皮肤；full_bleed 输出无透明满铺 RGB）。"""
    pal = ICON_VARIANTS.get(variant, ICON_VARIANTS[""])
    SS = 4 if size <= 540 else 2
    W = size * SS
    # Adaptive 前景层（108dp 全画布，系统裁剪中央 72dp=2/3 可视区）：
    # 120 网格按 0.82 居中映射 → 双气泡占 108dp 全画布 49.2%（占 72dp 可视区 73.8%、66dp 安全圆 ~80%），圆形遮罩零裁边；
    # 带底板图标（legacy / iOS / OHOS）整图即可视区，双气泡按 0.82 * (108/72) = 1.23 同比例居中放大，四态视觉严格一致。
    bg_scale = W / 120.0
    fg_ratio = 0.82 if not with_bg else 1.23
    scale = (W * fg_ratio) / 120.0
    ox = (W - 120.0 * scale) / 2.0
    oy = (W - 120.0 * scale) / 2.0

    def tx(x): return ox + x * scale
    def ty(y): return oy + y * scale
    def tr(v): return v * scale

    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    if with_bg:
        c1_rgb, c2_rgb = pal["bg1"], pal["bg2"]
        bg = _make_diagonal_gradient(W, c1_rgb, c2_rgb)
        if full_bleed:
            img.paste(bg, (0, 0))
        else:
            mask = Image.new("L", (W, W), 0)
            mdraw = ImageDraw.Draw(mask)
            if circle_mask:
                mdraw.ellipse([0, 0, W - 1, W - 1], fill=255)
            else:
                mdraw.rounded_rectangle([0, 0, W - 1, W - 1], radius=int(round(bg_scale * 28)), fill=255)
            img.paste(bg, (0, 0), mask)
        draw = ImageDraw.Draw(img)

    left_b = pal["left_bubble"]
    draw.rounded_rectangle([tx(24), ty(24), tx(74), ty(62)], radius=int(round(tr(13))), fill=left_b)
    draw.polygon([(tx(24), ty(50)), (tx(39), ty(61)), (tx(25), ty(70))], fill=left_b)
    draw.ellipse([tx(24), ty(67), tx(28), ty(71)], fill=left_b)

    line_c = pal["left_line"]
    lw = int(round(tr(4.6)))
    draw_round_line(draw, (tx(36), ty(39)), (tx(60), ty(39)), lw, line_c)
    draw_round_line(draw, (tx(36), ty(48.5)), (tx(50), ty(48.5)), lw, line_c)

    right_b = pal["right_bubble"]
    draw.rounded_rectangle([tx(46), ty(43), tx(96), ty(83)], radius=int(round(tr(13))), fill=right_b)
    draw.polygon([(tx(74), ty(82)), (tx(85), ty(82)), (tx(91), ty(92.5))], fill=right_b)
    draw.ellipse([tx(88), ty(90), tx(92.5), ty(94.5)], fill=right_b)

    qm_c = pal["q_mark"]
    qw = tr(5.0)
    c1 = cubic_bezier((tx(64.5), ty(57.5)), (tx(64.5), ty(51.5)), (tx(77.5), ty(51.5)), (tx(77.5), ty(58.5)))
    c2 = cubic_bezier((tx(77.5), ty(58.5)), (tx(77.5), ty(63.2)), (tx(71.0), ty(63.5)), (tx(71.0), ty(68.5)))
    draw_thick_curve(draw, c1 + c2, qw, qm_c)
    dr = tr(3.2)
    draw.ellipse([tx(71) - dr, ty(75.8) - dr, tx(71) + dr, ty(75.8) + dr], fill=qm_c)

    out = img.resize((size, size), Image.Resampling.LANCZOS)
    return out.convert("RGB") if full_bleed else out


WENWEN_TILE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">
  <defs>
    <linearGradient id="ww-bg" x1="0" y1="0" x2="120" y2="120" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#3B66FF"/>
      <stop offset="100%" stop-color="#1E40AF"/>
    </linearGradient>
    <linearGradient id="ww-gd" x1="24" y1="24" x2="74" y2="62" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#FFD859"/>
      <stop offset="100%" stop-color="#F5B118"/>
    </linearGradient>
  </defs>
  <rect width="120" height="120" rx="28" fill="url(#ww-bg)"/>
  <g transform="translate(60 60) scale(1.23) translate(-60 -60)">
    <rect x="24" y="24" width="50" height="38" rx="13" fill="url(#ww-gd)"/>
    <path d="M24 50 L39 61 L25.5 70 Z" fill="url(#ww-gd)"/>
    <line x1="36" y1="39" x2="60" y2="39" stroke="#14213D" stroke-width="4.5" stroke-linecap="round"/>
    <line x1="36" y1="48.5" x2="50" y2="48.5" stroke="#14213D" stroke-width="4.5" stroke-linecap="round"/>
    <rect x="46" y="43" width="50" height="40" rx="13" fill="#FFFFFF"/>
    <path d="M74 82 L85 82 L90.5 92.5 Z" fill="#FFFFFF"/>
    <path d="M64.5 57.5 C64.5 51.5 77.5 51.5 77.5 58.5 C77.5 63.2 71 63.5 71 68.5" fill="none" stroke="#2F5BFF" stroke-width="5" stroke-linecap="round"/>
    <circle cx="71" cy="75.8" r="3.1" fill="#2F5BFF"/>
  </g>
</svg>
"""


def load_muse_frames(muse_dir: Path) -> dict[str, list[Image.Image]]:
    """从 wenwen-muse 9 张高清序列帧精灵表中切分出全部动态帧，供全套伴侣与流式动画复用。"""
    pack = json.loads((muse_dir / "pack.json").read_text(encoding="utf-8"))
    bank: dict[str, list[Image.Image]] = {}
    for anim_key, spec in pack.get("animations", {}).items():
        fw, fh = int(spec["frameW"]), int(spec["frameH"])
        cols = int(spec["cols"])
        n_frames = len(spec.get("frames", []))
        with Image.open(muse_dir / spec["sheet"]).convert("RGBA") as sheet:
            frames: list[Image.Image] = []
            for idx in range(max(1, n_frames)):
                r, c = divmod(idx, cols)
                box = (c * fw, r * fh, (c + 1) * fw, (r + 1) * fh)
                if box[2] <= sheet.width and box[3] <= sheet.height:
                    frames.append(sheet.crop(box).copy())
            if frames:
                bank[anim_key] = frames
    return bank


def pick_muse_anim_key(sheet_name: str) -> str:
    n = sheet_name.lower()
    if any(k in n for k in ["sleep", "rest"]):
        return "sleep"
    if any(k in n for k in ["wake"]):
        return "waking"
    if any(k in n for k in ["think"]):
        return "think"
    if any(k in n for k in ["type", "typing", "build", "work", "conduct", "juggl", "write"]):
        return "type"
    if any(k in n for k in ["happy", "smile", "thumb", "music", "double", "star", "celebrat"]):
        return "happy"
    if any(k in n for k in ["error", "cry", "annoy", "sad", "fail"]):
        return "cry"
    if any(k in n for k in ["roam", "swim", "walk", "hop", "drag", "carry", "sweep", "dangle"]):
        return "swim"
    if any(k in n for k in ["wave", "notif", "poke", "tickle", "look", "spout", "greet"]):
        return "wave"
    return "idle"


def render_muse_cell(src_img: Image.Image, cell_w: int, cell_h: int) -> Image.Image:
    cell = Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
    pad_x = max(1, cell_w // 18)
    pad_y = max(1, cell_h // 18)
    avail_w = max(8, cell_w - pad_x * 2)
    avail_h = max(8, cell_h - pad_y * 2)
    scale = min(avail_w / src_img.width, avail_h / src_img.height)
    new_w = max(1, int(round(src_img.width * scale)))
    new_h = max(1, int(round(src_img.height * scale)))
    resized = src_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    x = (cell_w - new_w) // 2
    y = max(0, cell_h - new_h - pad_y // 2)
    cell.alpha_composite(resized, (x, y))
    return cell


def rebuild_pet_pack_sheets(pack_dir: Path, muse_bank: dict[str, list[Image.Image]], new_name: str) -> int:
    pack_file = pack_dir / "pack.json"
    if not pack_file.is_file():
        return 0
    pack = json.loads(pack_file.read_text(encoding="utf-8"))
    pack["name"] = new_name
    pack["author"] = "wenwenai.cn"
    pack["license"] = "问问Ai (wenwenai.cn) 专属 Muse 动态桌宠"
    pack["source"] = "https://wenwenai.cn"
    pack_file.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    sheet_specs = {}
    for anim in pack.get("animations", {}).values():
        sheet_specs[anim["sheet"]] = (int(anim["frameW"]), int(anim["frameH"]), int(anim["cols"]))

    count = 0
    for sheet_name, (fw, fh, cols) in sheet_specs.items():
        sheet_path = pack_dir / sheet_name
        if not sheet_path.is_file():
            continue
        with Image.open(sheet_path) as orig:
            sw, sh = orig.size
        frames = muse_bank.get(pick_muse_anim_key(sheet_name)) or muse_bank["idle"]
        new_sheet = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        rows = max(1, sh // fh)
        actual_cols = max(1, min(cols, sw // fw))
        idx = 0
        for r in range(rows):
            for c in range(actual_cols):
                frame_img = frames[idx % len(frames)]
                cell = render_muse_cell(frame_img, fw, fh)
                new_sheet.alpha_composite(cell, (c * fw, r * fh))
                idx += 1
        _save_if_pixels_differ(new_sheet, sheet_path, format="PNG", optimize=True)
        count += 1
    return count


def install_muse_pack_and_defaults(repo_root: Path, muse_src_dir: Path) -> None:
    """安装原生 9 表高清 wenwen-muse 动态桌宠包并设为全局默认伴侣。"""
    dst_muse = repo_root / "app" / "assets" / "pets" / "wenwen-muse"
    if dst_muse.exists():
        shutil.rmtree(dst_muse)
    shutil.copytree(muse_src_dir, dst_muse)

    pubspec = repo_root / "app" / "pubspec.yaml"
    if pubspec.is_file():
        ptxt = pubspec.read_text(encoding="utf-8")
        if "assets/pets/wenwen-muse/" not in ptxt:
            ptxt = ptxt.replace(
                "    - assets/pets/deepy-whale/",
                "    - assets/pets/wenwen-muse/\n    - assets/pets/deepy-whale/",
            )
            pubspec.write_text(ptxt, encoding="utf-8")

    pet_prefs = repo_root / "app" / "lib" / "pets" / "pet_prefs.dart"
    if pet_prefs.is_file():
        ptxt = pet_prefs.read_text(encoding="utf-8")
        ptxt = re.sub(
            r"const builtInPets = \[[^\]]+\];",
            "const builtInPets = ['wenwen-muse', 'deepy-whale', 'whale-girl', 'pink-fish'];",
            ptxt,
        )
        ptxt = re.sub(
            r"const defaultPetId = '[^']+';",
            "const defaultPetId = 'wenwen-muse';",
            ptxt,
        )
        pet_prefs.write_text(ptxt, encoding="utf-8")

    pet_picker = repo_root / "app" / "lib" / "ui" / "pets" / "pet_picker.dart"
    if pet_picker.is_file():
        pktxt = pet_picker.read_text(encoding="utf-8")
        if "'wenwen-muse'" not in pktxt:
            pktxt = pktxt.replace(
                "  'deepy-whale': appL10n.botsPetDeepy,",
                "  'wenwen-muse': '问问仔 · Muse',\n  'deepy-whale': appL10n.botsPetDeepy,",
            )
            pet_picker.write_text(pktxt, encoding="utf-8")

    probe_kt = repo_root / "app" / "android" / "app" / "src" / "main" / "kotlin" / "io" / "github" / "ccch1mneyyy" / "dsh_app" / "pet" / "PetOverlayProbe.kt"
    if probe_kt.is_file():
        prtxt = probe_kt.read_text(encoding="utf-8")
        prtxt = prtxt.replace('?: "whale-girl"', '?: "wenwen-muse"')
        probe_kt.write_text(prtxt, encoding="utf-8")


def rebuild_whale_and_widgets(repo_root: Path, muse_bank: dict[str, list[Image.Image]]) -> None:
    whale_dir = repo_root / "app" / "assets" / "whale"
    whale_json = whale_dir / "whale.json"
    if whale_json.is_file():
        meta = json.loads(whale_json.read_text(encoding="utf-8"))
        fw, fh, cols = int(meta["frameWidth"]), int(meta["frameHeight"]), int(meta["columns"])
        level_frames = {
            1: muse_bank["wave"][:1],
            2: muse_bank["think"] * 2,
            3: muse_bank["type"] * 2,
            4: muse_bank["happy"] + muse_bank["type"] + muse_bank["wave"] + muse_bank["idle"][:4],
        }
        for level in meta.get("levels", []):
            img_path = whale_dir / level["image"]
            if not img_path.is_file():
                continue
            with Image.open(img_path) as orig:
                sw, sh = orig.size
            seq = level_frames.get(int(level["level"]), muse_bank["idle"])
            sheet = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
            rows = max(1, sh // fh)
            idx = 0
            for r in range(rows):
                for c in range(min(cols, sw // fw)):
                    cell = render_muse_cell(seq[idx % len(seq)], fw, fh)
                    sheet.alpha_composite(cell, (c * fw, r * fh))
                    idx += 1
            _save_if_pixels_differ(sheet, img_path, format="PNG", optimize=True)

    wt_dart = repo_root / "app" / "lib" / "ui" / "chat" / "widgets" / "whale_tail.dart"
    if wt_dart.is_file():
        wtxt = wt_dart.read_text(encoding="utf-8")
        # 全彩 Muse 逐帧清晰绘制（不做邻帧叠加残影与单色遮罩染色）
        wtxt = re.sub(
            r"      final a = phase\.floor\(\) % sheet\.frames;\n      final t = phase - phase\.floor\(\);\n      draws\.add\(\(sheet\.image, atlas\.frameRect\(a\), weight \* \(1 - t\)\)\);\n      if \(t > 0\) \{\n        final b = \(a \+ 1\) % sheet\.frames;\n        draws\.add\(\(sheet\.image, atlas\.frameRect\(b\), weight \* t\)\);\n      \}",
            "      final a = phase.floor() % sheet.frames;\n      draws.add((sheet.image, atlas.frameRect(a), weight));",
            wtxt,
        )
        wtxt = wtxt.replace("..blendMode = i == 0 ? BlendMode.srcOver : BlendMode.plus", "..blendMode = BlendMode.srcOver")
        wtxt = wtxt.replace("for (final (i, (image, src, weight)) in draws.indexed) {", "for (final (image, src, weight) in draws) {")
        wtxt = re.sub(
            r"\.\.(?:colorFilter|color)\s*=[^\n]+",
            "..color = Color.fromRGBO(255, 255, 255, weight.clamp(0.0, 1.0)),",
            wtxt,
        )
        wt_dart.write_text(wtxt, encoding="utf-8")

    # 2️⃣ 新对话首页正中央的 Muse 放大到 68dp 且全彩 100% 不透明
    es_dart = repo_root / "app" / "lib" / "ui" / "chat" / "empty_state.dart"
    if es_dart.is_file():
        etxt = es_dart.read_text(encoding="utf-8")
        etxt = re.sub(
            r"ThemeHeroStyle\.whale\s*=>\s*WhaleTail\(.*?\n      \),",
            "ThemeHeroStyle.whale => const WhaleTail(\n        still: true,\n        height: 68,\n        color: Color(0xFFFFFFFF),\n      ),",
            etxt,
            flags=re.DOTALL,
        )
        etxt = etxt.replace("color: whaleColorFor(theme.brightness).withValues(alpha: 0.4),", "color: const Color(0xFFFFFFFF),")
        etxt = etxt.replace("color: Colors.white,", "color: const Color(0xFFFFFFFF),")
        etxt = re.sub(
            r"WhaleTail\(\s*still:\s*true,\s*height:\s*\d+(?:\.\d+)?,",
            "WhaleTail(\n                        still: true,\n                        height: 68,",
            etxt,
        )
        es_dart.write_text(etxt, encoding="utf-8")

    star_webp = repo_root / "app" / "assets" / "star" / "star_whale.webp"
    if star_webp.is_file():
        _save_if_pixels_differ(render_muse_cell(muse_bank["happy"][2], 240, 240), star_webp, format="WEBP", lossless=True)

    nodpi = repo_root / "app" / "android" / "app" / "src" / "main" / "res" / "drawable-nodpi"
    mapping = {
        "companion_widget_idle.png": muse_bank["idle"][0],
        "companion_widget_happy.png": muse_bank["happy"][2],
        "companion_widget_sleeping.png": muse_bank["sleep"][2],
    }
    for dst_name, frame_img in mapping.items():
        dst = nodpi / dst_name
        if dst.is_file():
            _save_if_pixels_differ(render_muse_cell(frame_img, 240, 240), dst, format="PNG", optimize=True)


def replace_android_icons(repo_root: Path) -> None:
    """3️⃣ 生成 4 款真正不同配色的桌面图标（经典问问蓝、暗夜流金、凝霜白玉、水墨丹青）。"""
    res_dir = repo_root / "app" / "android" / "app" / "src" / "main" / "res"
    densities = {
        "mipmap-mdpi": (48, 108),
        "mipmap-hdpi": (72, 162),
        "mipmap-xhdpi": (96, 216),
        "mipmap-xxhdpi": (144, 324),
        "mipmap-xxxhdpi": (192, 432),
    }
    for density, (launcher_px, fg_px) in densities.items():
        ddir = res_dir / density
        if not ddir.is_dir():
            continue
        for variant in ["", "_night", "_frost", "_ink"]:
            ic_main = render_scheme_c(launcher_px, with_bg=True, circle_mask=False, variant=variant)
            ic_round = render_scheme_c(launcher_px, with_bg=True, circle_mask=True, variant=variant)
            ic_fg = render_scheme_c(fg_px, with_bg=False, variant=variant)
            _save_if_pixels_differ(ic_main, ddir / f"ic_launcher{variant}.png", format="PNG", optimize=True)
            _save_if_pixels_differ(ic_round, ddir / f"ic_launcher{variant}_round.png", format="PNG", optimize=True)
            _save_if_pixels_differ(ic_fg, ddir / f"ic_launcher{variant}_foreground.png", format="PNG", optimize=True)

    drawable_dir = res_dir / "drawable"
    for bg_name, variant in [
        ("ic_launcher_background.xml", ""),
        ("ic_launcher_night_background.xml", "_night"),
        ("ic_launcher_frost_background.xml", "_frost"),
        ("ic_launcher_ink_background.xml", "_ink"),
    ]:
        pal = ICON_VARIANTS[variant]
        c1, c2 = pal["bg1"], pal["bg2"]
        hex1 = f"#FF{c1[0]:02X}{c1[1]:02X}{c1[2]:02X}"
        hex2 = f"#FF{c2[0]:02X}{c2[1]:02X}{c2[2]:02X}"
        bg_file = drawable_dir / bg_name
        if bg_file.is_file():
            # 与 AppIconArt.start/end 及 app_icon_picker_test.dart「background gradients」契约一致：
            # 108 网格、同一对角线、8 位十六进制 ARGB 双色渐变。底板不再是纯色方砖，
            # 系统再套遮罩时只有「一层底色 + 双气泡」，无双叠。
            bg_file.write_text(
                '<?xml version="1.0" encoding="utf-8"?>\n'
                '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
                '    xmlns:aapt="http://schemas.android.com/aapt"\n'
                '    android:width="108dp"\n'
                '    android:height="108dp"\n'
                '    android:viewportWidth="108"\n'
                '    android:viewportHeight="108">\n'
                '    <path android:pathData="M0,0h108v108h-108z">\n'
                '        <aapt:attr name="android:fillColor">\n'
                '            <gradient\n'
                '                android:type="linear"\n'
                '                android:startX="7.57"\n'
                '                android:startY="-5.87"\n'
                '                android:endX="100.43"\n'
                '                android:endY="113.87">\n'
                f'                <item android:offset="0" android:color="{hex1}" />\n'
                f'                <item android:offset="1" android:color="{hex2}" />\n'
                '            </gradient>\n'
                '        </aapt:attr>\n'
                '    </path>\n'
                '</vector>\n',
                encoding="utf-8",
            )
    (drawable_dir / "ic_launcher_monochrome.xml").write_text(MONOCHROME_XML, encoding="utf-8")
    (drawable_dir / "ic_stat_dsh.xml").write_text(IC_STAT_XML, encoding="utf-8")


WENWEN_LAUNCH_PAINTER_DART = """// WENWEN_LAUNCH_LOGO_ANIMATION
// 问问Ai (wenwenai.cn) 4.3 秒纯 Canvas 品牌开机动画（1:1 兼容 WhaleScene / WhalePainter / WhaleColours 契约）。
import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/material.dart';

import '../../launch/custom_launch.dart';
import '../../launch/whale_motion.dart';
import '../theme/theme.dart';

double _clamp01(double v) => v <= 0 ? 0 : (v >= 1 ? 1 : v);

double _span(double t, double a, double b) => _clamp01((t - a) / (b - a));

double _lerp(double a, double b, double t) => a + (b - a) * t;

/// 阻尼弹簧微振（tau >= 0，单位秒，t=0 与稳态均为 0）。
double _dampedPulse(double tau, {double freq = 4.2, double decay = 6.8}) {
  if (tau <= 0 || tau >= 1.2) return 0;
  return math.exp(-tau * decay) * math.sin(2 * math.pi * freq * tau);
}

/// 开机动画浮现的品牌字标（固定文案，独立于 AppInfo.name）。
const _wordmarkText = '遇事不决，问问 Ai';

/// 字标在 390 逻辑舞台上的最大宽度（左右各留约 24px 安全边距）。
const _wordmarkMaxWidth = 342.0;

/// 保持与上游调用方及单元测试完全一致的场景句柄签名。
class WhaleScene {
  WhaleScene({required this.dark, this.icon, TextStyle? text})
    : colours = dark ? WhaleColours.dark : WhaleColours.light,
      _style = _wordmarkStyle(dark, text) {
    _letters = [for (final ch in _wordmarkText.split('')) _letter(ch, _style)..layout()];
    _sheened = List.filled(_letters.length, null);
  }

  /// 以 [WhaleMotion.wordmarkSize] 为基准，超宽时按比例缩小字号与字距，保证单行居中不溢出。
  static TextStyle _wordmarkStyle(bool dark, TextStyle? text) {
    final base = (text ?? const TextStyle()).merge(
      AppType.wordmark(size: WhaleMotion.wordmarkSize, color: dark ? LaunchColors.paper : LaunchColors.ink),
    );
    final probe = _letter(_wordmarkText, base)..layout();
    final width = probe.width;
    probe.dispose();
    if (width <= _wordmarkMaxWidth) return base;
    final k = _wordmarkMaxWidth / width;
    return base.copyWith(fontSize: base.fontSize! * k, letterSpacing: base.letterSpacing! * k);
  }

  final bool dark;
  final ui.Image? icon;
  final WhaleColours colours;
  final TextStyle _style;
  late final List<TextPainter> _letters;
  late final List<TextPainter?> _sheened;

  static TextPainter _letter(String ch, TextStyle style) => TextPainter(
    text: TextSpan(text: ch, style: style),
    textDirection: TextDirection.ltr,
    textScaler: TextScaler.noScaling,
  );

  TextPainter _sheen(int i, double at) {
    final word = _style.color!;
    final light = Color.lerp(word, colours.sheen, colours.sheenMix)!;
    final style = _style.copyWith(
      foreground: Paint()
        ..shader = ui.Gradient.linear(Offset(at - 28, 0), Offset(at + 28, 0), [word, light, word], const [0, 0.5, 1]),
    );
    final letter = _sheened[i] ??= _letter(_wordmarkText[i], style);
    return letter
      ..text = TextSpan(text: _wordmarkText[i], style: style)
      ..layout();
  }

  void dispose() {
    for (final letter in [..._letters, ..._sheened]) {
      letter?.dispose();
    }
  }
}

/// 4.3 秒（4300ms）「问问Ai 双气泡 Logo」旗舰开机动画绘制器。
class WhalePainter extends CustomPainter {
  WhalePainter({required this.scene, required this.cover, required this.progress}) : super(repaint: progress);

  final WhaleScene scene;
  final Rect cover;
  final Animation<double> progress;

  WhaleColours get _c => scene.colours;

  static const _cx = WhaleMotion.cx;
  static const _cy = WhaleMotion.cy;
  static const _danceTileSide = 124.0;
  static const _finalTileSide = 112.0;
  static const _lockupRise = 26.0;
  static const _wordmarkBaseline = _cy + 64.0;
  static const _bubbleVisScale = 1.23;

  // ── 120×120 方案 C 标准矢量轮廓（与 brand_mark.dart / wenwen-icon.svg 1:1 对齐） ──

  static final _tileRRect = RRect.fromRectAndRadius(Rect.fromLTWH(0, 0, 120, 120), Radius.circular(28));

  static final Path _tilePath = Path()..addRRect(_tileRRect);

  static final Path _goldBubblePath = Path()
    ..moveTo(24, 37)
    ..cubicTo(24, 29.82, 29.82, 24, 37, 24)
    ..lineTo(61, 24)
    ..cubicTo(68.18, 24, 74, 29.82, 74, 37)
    ..lineTo(74, 49)
    ..cubicTo(74, 56.18, 68.18, 62, 61, 62)
    ..lineTo(37, 62)
    ..lineTo(26.5, 70)
    ..cubicTo(25.2, 71, 24, 70, 24, 68.4)
    ..close();

  static final Path _whiteBubblePath = Path()
    ..moveTo(46, 56)
    ..cubicTo(46, 48.82, 51.82, 43, 59, 43)
    ..lineTo(83, 43)
    ..cubicTo(90.18, 43, 96, 48.82, 96, 56)
    ..lineTo(96, 70)
    ..cubicTo(96, 77.18, 90.18, 83, 83, 83)
    ..lineTo(82, 83)
    ..lineTo(91, 91.5)
    ..cubicTo(92.2, 92.6, 90.5, 94.2, 89, 93.4)
    ..lineTo(74, 83)
    ..lineTo(59, 83)
    ..cubicTo(51.82, 83, 46, 77.18, 46, 70)
    ..close();

  static final Path _qCurvePath = Path()
    ..moveTo(64.5, 57.5)
    ..cubicTo(64.5, 51.5, 77.5, 51.5, 77.5, 58.5)
    ..cubicTo(77.5, 63.2, 71.0, 63.5, 71.0, 68.5);

  static final ui.PathMetric _qMetric = _qCurvePath.computeMetrics().first;

  static final Path _diamondStar = Path()
    ..moveTo(0, -1)
    ..quadraticBezierTo(0.18, -0.18, 1, 0)
    ..quadraticBezierTo(0.18, 0.18, 0, 1)
    ..quadraticBezierTo(-0.18, 0.18, -1, 0)
    ..quadraticBezierTo(-0.18, -0.18, 0, -1)
    ..close();

  // 10 颗克制定向星光粒子：(角度 rad, 起始半径, 飞行距离, 延迟 ms, 大小, 是否星芒, 是否金色)
  static const List<(double, double, double, double, double, bool, bool)> _motes = [
    (-2.45, 48, 36, 0, 3.8, true, true),
    (-1.72, 52, 30, 45, 2.5, false, false),
    (-0.92, 50, 38, 20, 4.0, true, false),
    (-0.24, 54, 32, 70, 2.6, false, true),
    (0.42, 50, 36, 35, 3.6, true, true),
    (1.08, 52, 30, 85, 2.4, false, false),
    (1.75, 48, 34, 50, 3.4, true, false),
    (2.42, 52, 32, 65, 2.6, false, true),
    (-2.95, 50, 28, 95, 2.3, false, false),
    (0.05, 44, 40, 15, 3.2, true, true),
  ];

  @override
  void paint(Canvas canvas, Size size) {
    final t = WhaleMotion.total.inMilliseconds * _clamp01(progress.value);
    final sc = math.min(cover.width / WhaleMotion.icon, size.height / 620);
    final coverSide = cover.width / sc;

    canvas
      ..save()
      ..translate(cover.center.dx, cover.center.dy)
      ..scale(sc)
      ..translate(-_cx, -_cy);

    _paintScene(canvas, t, coverSide);
    canvas.restore();
  }

  void _paintScene(Canvas canvas, double t, double coverSide) {
    // ── 整体舞台纵轴与尺寸演进 ──
    final crouch = t < 175 ? math.sin(math.pi * (t / 175)) : 0.0;
    final lift = Curves.easeInOutCubic.transform(_span(t, 165, 430));
    final settleLockup = Curves.easeInOutCubic.transform(_span(t, 2250, 2900));

    final stageY = _cy + 2.5 * crouch - 8.0 * lift - (_lockupRise - 8.0) * settleLockup;
    final center = Offset(_cx, stageY);

    // 1930ms 重聚落定时的弹性呼吸
    final mergePulse = _dampedPulse((t - 1890) / 1000, freq: 3.8, decay: 6.2);
    final breathScale = 1.0 - 0.036 * crouch + 0.038 * lift * (1 - _span(t, 430, 760)) + 0.032 * mergePulse;
    final tileSide = _lerp(_danceTileSide, _finalTileSide, settleLockup) * breathScale;

    // 1. 背景柔光晕与流光波纹（430ms 节拍环 + 430–1520ms 双色电光蓝/暖阳金扩散波纹）
    _paintAmbientAndWaves(canvas, center, t);

    // 2. 首帧系统图标无缝交接 + 双气泡解构环绕与重聚绘制
    _paintLogoChoreography(canvas, center, t, coverSide, tileSide);

    // 3. 1740–2380ms 重聚时刻的克制星光粒子
    _paintStarlightMotes(canvas, center, t);

    // 4. 2350–4300ms 底部流光水线与「问问Ai」字标柔和上浮 + 镜面高光扫过
    _paintWordmarkLockup(canvas, t);
  }

  void _paintAmbientAndWaves(Canvas canvas, Offset center, double t) {
    // 中心能量底晕（在解构至重聚阶段柔和托底，3350ms 前完全收净）
    final auraIn = Curves.easeInOutCubic.transform(_span(t, 320, 720));
    final auraOut = 1.0 - Curves.easeInOutCubic.transform(_span(t, 2350, 3250));
    final aura = auraIn * auraOut;
    if (aura > 0.005) {
      const r = 108.0;
      canvas.drawCircle(
        center,
        r,
        Paint()
          ..shader = ui.Gradient.radial(
            center,
            r,
            [
              _c.waveBlue.withValues(alpha: _c.auraPeak * aura),
              _c.goldTop.withValues(alpha: _c.auraPeak * 0.42 * aura),
              _c.waveBlue.withValues(alpha: 0),
            ],
            const [0.0, 0.48, 1.0],
          ),
      );
    }

    // 430ms 节拍 1：首轮柔光脉冲双环
    _paintWaveRing(canvas, center, t, startMs: 415, durationMs: 620, r0: 54, r1: 124, color: _c.waveBlue, peakAlpha: 0.46, stroke0: 2.8);
    _paintWaveRing(canvas, center, t, startMs: 455, durationMs: 640, r0: 44, r1: 106, color: _c.goldMid, peakAlpha: 0.38, stroke0: 2.0);

    // 760ms 蓄力 → 1000ms 节拍 3：第二轮双色流光波纹 + 环绕光弧
    _paintWaveRing(canvas, center, t, startMs: 960, durationMs: 680, r0: 46, r1: 132, color: _c.waveBlue, peakAlpha: 0.42, stroke0: 2.4);
    _paintWaveRing(canvas, center, t, startMs: 1010, durationMs: 660, r0: 36, r1: 112, color: _c.goldTop, peakAlpha: 0.34, stroke0: 1.8);

    // 520–1620ms 双轨旋转流光弧（呼应双气泡环绕轨迹）
    final arcIn = Curves.easeInOutCubic.transform(_span(t, 480, 760));
    final arcOut = 1.0 - Curves.easeInCubic.transform(_span(t, 1260, 1620));
    final arcAlpha = arcIn * arcOut;
    if (arcAlpha > 0.01) {
      final rot = -0.6 + 3.4 * Curves.easeInOutCubic.transform(_span(t, 480, 1620));
      final r = 64.0 + 10.0 * math.sin(math.pi * _span(t, 480, 1620));
      final rect = Rect.fromCircle(center: center, radius: r);
      canvas
        ..drawArc(
          rect,
          rot,
          1.35,
          false,
          Paint()
            ..style = PaintingStyle.stroke
            ..strokeWidth = 2.0
            ..strokeCap = StrokeCap.round
            ..color = _c.goldMid.withValues(alpha: 0.48 * arcAlpha),
        )
        ..drawArc(
          rect,
          rot + math.pi,
          1.35,
          false,
          Paint()
            ..style = PaintingStyle.stroke
            ..strokeWidth = 2.0
            ..strokeCap = StrokeCap.round
            ..color = _c.waveBlue.withValues(alpha: 0.52 * arcAlpha),
        );
    }

    // 1930ms 节拍 5：双气泡重聚落定光环
    _paintWaveRing(canvas, center, t, startMs: 1880, durationMs: 560, r0: 54, r1: 102, color: _c.waveBlue, peakAlpha: 0.36, stroke0: 2.2);
  }

  void _paintWaveRing(
    Canvas canvas,
    Offset center,
    double t, {
    required double startMs,
    required double durationMs,
    required double r0,
    required double r1,
    required Color color,
    required double peakAlpha,
    required double stroke0,
  }) {
    final p = _span(t, startMs, startMs + durationMs);
    if (p <= 0 || p >= 1) return;
    final e = Curves.easeOutCubic.transform(p);
    final r = _lerp(r0, r1, e);
    final fade = math.min(1.0, p / 0.14) * math.pow(1.0 - p, 1.45).toDouble();
    canvas.drawCircle(
      center,
      r,
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = _lerp(stroke0, 0.6, e)
        ..color = color.withValues(alpha: peakAlpha * fade),
    );
  }

  void _paintLogoChoreography(Canvas canvas, Offset center, double t, double coverSide, double tileSide) {
    final icon = scene.icon;
    final crouch = t < 175 ? math.sin(math.pi * (t / 175)) : 0.0;
    final handScale = 1.0 - 0.036 * crouch;
    final handCoverSide = coverSide * handScale;

    // 首帧交接（60–220ms）：系统图标位图淡出，底部以 100% 不透明同圆心、同直径、同气泡比例（1.23）矢量圆承接，
    // 彻底消除半透明透底与 t=0.25s 双气泡大小重影；220ms 位图完全退场后，220–430ms 单一纯矢量平滑缩小并形变圆角（60 → 28）。
    final iconFade = icon != null ? (1.0 - Curves.easeInOutCubic.transform(_span(t, 60, 220))) : 0.0;
    final vectorAppear = icon != null
        ? _clamp01((t - 50) / 20)
        : Curves.easeInOutCubic.transform(_span(t, 0, 210));

    if (vectorAppear > 0.004) {
      final handOverMorph = icon != null ? Curves.easeInOutCubic.transform(_span(t, 220, 430)) : 1.0;
      final effectiveSide = icon != null ? _lerp(handCoverSide, tileSide, handOverMorph) : tileSide;
      final tileRadius = icon != null ? _lerp(60.0, 28.0, handOverMorph) : 28.0;
      final unit = effectiveSide / 120.0;

      // 圆角蓝底透明度：430–730ms 解构消融为流光波纹，1260–1820ms 凝聚重现
      final plateDissolve = Curves.easeInOutCubic.transform(_span(t, 430, 730));
      final plateReform = Curves.easeInOutCubic.transform(_span(t, 1260, 1820));
      final tileAlpha = vectorAppear * ((1.0 - plateDissolve) + plateDissolve * plateReform);
      final tileScale = t < 1000
          ? _lerp(1.0, 0.86, plateDissolve)
          : _lerp(0.84, 1.0, Curves.easeOutBack.transform(_span(t, 1240, 1880)).clamp(0.0, 1.04));

      canvas
        ..save()
        ..translate(center.dx, center.dy)
        ..scale(unit)
        ..translate(-60, -60);

      // 2a. 绘制问问蓝圆角底板（#3B66FF → #2F5BFF → #1E40AF）与立体阴影
      if (tileAlpha > 0.008) {
        canvas
          ..save()
          ..translate(60, 60)
          ..scale(tileScale)
          ..translate(-60, -60);
        _paintBlueTile(canvas, t, tileAlpha, tileRadius, handOverMorph);
        canvas.restore();
      }

      // 2b. 计算双气泡 430–1900ms 的 360° 对称环绕回旋与重聚物理轨迹（居中按 1.23 同步可视比例）
      final (goldOffset, whiteOffset, bubbleTilt, bubbleScale, orbitTrailAlpha) = _bubbleDance(t);

      canvas
        ..save()
        ..translate(60, 60)
        ..scale(_bubbleVisScale)
        ..translate(-60, -60);

      // 环绕阶段尾迹微光弧
      if (orbitTrailAlpha > 0.01) {
        final pivot = const Offset(60, 53);
        final gPos = const Offset(49, 43) + goldOffset;
        final wPos = const Offset(71, 63) + whiteOffset;
        final gAngle = math.atan2(gPos.dy - pivot.dy, gPos.dx - pivot.dx);
        final wAngle = math.atan2(wPos.dy - pivot.dy, wPos.dx - pivot.dx);
        final gR = (gPos - pivot).distance;
        final wR = (wPos - pivot).distance;
        canvas
          ..drawArc(
            Rect.fromCircle(center: pivot, radius: gR),
            gAngle - 0.68,
            0.62,
            false,
            Paint()
              ..style = PaintingStyle.stroke
              ..strokeWidth = 3.2
              ..strokeCap = StrokeCap.round
              ..color = _c.goldTop.withValues(alpha: 0.42 * orbitTrailAlpha * vectorAppear),
          )
          ..drawArc(
            Rect.fromCircle(center: pivot, radius: wR),
            wAngle - 0.68,
            0.62,
            false,
            Paint()
              ..style = PaintingStyle.stroke
              ..strokeWidth = 3.2
              ..strokeCap = StrokeCap.round
              ..color = _c.waveBlue.withValues(alpha: 0.42 * orbitTrailAlpha * vectorAppear),
          );
      }

      // 2c. 绘制左上暖阳金提问气泡 + 两条 #14213D 提问横线
      _paintGoldBubble(canvas, t, vectorAppear, goldOffset, bubbleTilt, bubbleScale, handOverMorph);

      // 2d. 绘制右下纯白解答气泡 + #2F5BFF 问号流光描边
      _paintWhiteBubble(canvas, t, vectorAppear, whiteOffset, -bubbleTilt, bubbleScale, handOverMorph);

      canvas.restore();

      // 2e. 绘制右上深海蓝 #14213D 胶囊 `ai` 小标（1960–2260ms 卡点点亮，定格保留）
      _paintAiPillBadge(canvas, t, vectorAppear);

      // 2f. 2140–2720ms 斜向镜面高光掠过整个圆角 Logo
      _paintTileSpecularSweep(canvas, t, tileAlpha);

      canvas.restore();
    }

    // 首帧系统图标置顶叠化（t=0 时 100% 原样覆盖在 cover 方框内，零跳变）
    if (icon != null && iconFade > 0.004) {
      final side = handCoverSide;
      canvas.drawImageRect(
        icon,
        Rect.fromLTWH(0, 0, icon.width.toDouble(), icon.height.toDouble()),
        Rect.fromCenter(center: center, width: side, height: side),
        Paint()
          ..filterQuality = FilterQuality.high
          ..color = Color.fromRGBO(255, 255, 255, iconFade),
      );
    }
  }

  /// 双气泡围绕中心点 (60, 53) 的 360° 对称环绕与重聚弹性落定。
  (Offset, Offset, double, double, double) _bubbleDance(double t) {
    if (t <= 430) return (Offset.zero, Offset.zero, 0.0, 1.0, 0.0);
    if (t < 1900) {
      final s = _span(t, 430, 1900);
      // 430→1000ms 外扩加速起舞，1000→1900ms 沿贝塞尔螺线回旋落回原位（整整一圈 2π 保证零折角）
      final orbitEase = s < 0.39
          ? 0.42 * Curves.easeInOutCubic.transform(s / 0.39)
          : 0.42 + 0.58 * Curves.easeInOutCubic.transform((s - 0.39) / 0.61);
      final dTheta = 2 * math.pi * orbitEase;

      // sin²(πs)：两端速度为零，消除 s=0 处 pow(s,0.84) 的无穷大导数（气泡瞬间外甩的顿挫）。
      final se = math.sin(math.pi * s);
      final radialEnv = se * se;
      const r0 = 14.8660687; // hypot(11, 10)
      final r = r0 + 21.5 * radialEnv;

      const pivot = Offset(60, 53);
      const goldRest = Offset(49, 43);
      const whiteRest = Offset(71, 63);
      final baseGoldTheta = math.atan2(goldRest.dy - pivot.dy, goldRest.dx - pivot.dx);

      final gTheta = baseGoldTheta + dTheta;
      final wTheta = gTheta + math.pi;

      final gNow = pivot + Offset(math.cos(gTheta) * r, math.sin(gTheta) * r);
      final wNow = pivot + Offset(math.cos(wTheta) * r, math.sin(wTheta) * r);

      final tilt = 0.15 * math.sin(2 * math.pi * orbitEase);
      final scale = 1.0 + 0.075 * radialEnv;
      final trail = math.sin(math.pi * s);
      return (gNow - goldRest, wNow - whiteRest, tilt, scale, trail);
    }

    // 1900–2300ms 重聚碰撞后的轻微弹性回弹，2300ms 后完全归零静止
    final kiss = _dampedPulse((t - 1900) / 1000, freq: 4.4, decay: 7.2);
    if (kiss.abs() < 1e-4) return (Offset.zero, Offset.zero, 0.0, 1.0, 0.0);
    final push = Offset(-1.8 * kiss, -1.6 * kiss);
    return (push, -push, 0.025 * kiss, 1.0 + 0.024 * kiss, 0.0);
  }

  void _paintBlueTile(Canvas canvas, double t, double alpha, double radius, double morph) {
    final tile = RRect.fromRectAndRadius(const Rect.fromLTWH(0, 0, 120, 120), Radius.circular(radius));
    // 柔和底部投影
    if (morph > 0.01) {
      canvas.drawRRect(
        tile.shift(const Offset(0, 5.5)),
        Paint()
          ..color = _c.tileShadow.withValues(alpha: _c.tileShadow.a * alpha * morph)
          ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 8.5),
      );
    }

    // 经典问问蓝圆角底（浅色与深色模式均与默认 mist 图标 #3B66FF→#1E40AF 保持一致）
    canvas.drawRRect(
      tile,
      Paint()
        ..shader = ui.Gradient.linear(
          const Offset(0, 0),
          const Offset(120, 120),
          [
            _c.tileTop.withValues(alpha: alpha),
            _c.tileMid.withValues(alpha: alpha),
            _c.tileBottom.withValues(alpha: alpha),
          ],
          const [0.0, 0.46, 1.0],
        ),
    );

    // 细腻内高光描边（深色底上提升轮廓精致感）
    if (morph > 0.01) {
      canvas.drawRRect(
        tile.deflate(0.6),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.1
          ..shader = ui.Gradient.linear(
            const Offset(0, 0),
            const Offset(120, 120),
            [
              Colors.white.withValues(alpha: (_c.darkMode ? 0.30 : 0.22) * alpha * morph),
              Colors.white.withValues(alpha: 0.04 * alpha * morph),
            ],
          ),
      );
    }

    // 1860–2260ms 重聚完成瞬间的流光外框呼吸
    final sealGlow = math.sin(math.pi * _span(t, 1840, 2280));
    if (sealGlow > 0.01) {
      canvas.drawRRect(
        tile.inflate(1.2),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2.4
          ..color = _c.goldTop.withValues(alpha: 0.42 * sealGlow * alpha),
      );
    }
  }

  void _paintGoldBubble(
    Canvas canvas,
    double t,
    double masterAlpha,
    Offset offset,
    double tilt,
    double scale,
    double shadowMorph,
  ) {
    const pivot = Offset(49, 43);
    canvas
      ..save()
      ..translate(pivot.dx + offset.dx, pivot.dy + offset.dy)
      ..rotate(tilt)
      ..scale(scale)
      ..translate(-pivot.dx, -pivot.dy);

    // 气泡柔和投影
    if (shadowMorph > 0.01) {
      canvas.drawPath(
        _goldBubblePath.shift(const Offset(0, 2.4)),
        Paint()
          ..color = Color.fromRGBO(12, 24, 68, 0.18 * masterAlpha * shadowMorph)
          ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 3.2),
      );
    }

    // 暖阳金渐变主体（#FFD859 → #FFC93C → #F5B118）
    canvas.drawPath(
      _goldBubblePath,
      Paint()
        ..shader = ui.Gradient.linear(
          const Offset(24, 24),
          const Offset(74, 64),
          [
            _c.goldTop.withValues(alpha: masterAlpha),
            _c.goldMid.withValues(alpha: masterAlpha),
            _c.goldBottom.withValues(alpha: masterAlpha),
          ],
          const [0.0, 0.55, 1.0],
        ),
    );

    // 两条 #14213D 深海蓝提问胶囊横线：首帧完整显示，环绕后在 1360–1740ms 重新流利书写
    double line1 = 1.0;
    double line2 = 1.0;
    double lineAlpha = masterAlpha;
    if (t > 430 && t < 1760) {
      if (t < 1340) {
        final dim = Curves.easeOutCubic.transform(_span(t, 430, 680));
        lineAlpha = masterAlpha * _lerp(1.0, 0.32, dim);
      } else {
        line1 = Curves.easeOutCubic.transform(_span(t, 1340, 1580));
        line2 = Curves.easeOutCubic.transform(_span(t, 1480, 1740));
      }
    }

    final linePaint = Paint()
      ..color = const Color(0xFF14213D).withValues(alpha: lineAlpha)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 4.5
      ..strokeCap = StrokeCap.round;

    if (line1 > 0.01) {
      canvas.drawLine(const Offset(36, 39), Offset(_lerp(36, 60, line1), 39), linePaint);
    }
    if (line2 > 0.01) {
      canvas.drawLine(const Offset(36, 48.5), Offset(_lerp(36, 50, line2), 48.5), linePaint);
    }

    canvas.restore();
  }

  void _paintWhiteBubble(
    Canvas canvas,
    double t,
    double masterAlpha,
    Offset offset,
    double tilt,
    double scale,
    double shadowMorph,
  ) {
    const pivot = Offset(71, 63);
    canvas
      ..save()
      ..translate(pivot.dx + offset.dx, pivot.dy + offset.dy)
      ..rotate(tilt)
      ..scale(scale)
      ..translate(-pivot.dx, -pivot.dy);

    // 解答气泡叠在金色气泡之上的立体层间阴影
    if (shadowMorph > 0.01) {
      canvas.drawPath(
        _whiteBubblePath.shift(const Offset(0, 3.0)),
        Paint()
          ..color = Color.fromRGBO(10, 22, 66, 0.22 * masterAlpha * shadowMorph)
          ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 4.2),
      );
    }

    canvas.drawPath(
      _whiteBubblePath,
      Paint()..color = const Color(0xFFFFFFFF).withValues(alpha: masterAlpha),
    );

    // 问号 `?` 描边状态：
    // - 0–430ms 完整显示（无缝承接系统图标）
    // - 430–680ms 化为一颗中心蓝光核随气泡轻盈旋转
    // - 1520–2040ms 问问蓝 #2F5BFF 路径流光描边 + 彗星光头牵引
    // - 2020–2250ms 底部圆点弹性落定（卡点 2250ms 第 6 拍清脆震动）
    const qColor = Color(0xFF2F5BFF);
    if (t <= 680) {
      final fade = 1.0 - Curves.easeInOutCubic.transform(_span(t, 430, 680));
      if (fade > 0.01) {
        canvas
          ..drawPath(
            _qCurvePath,
            Paint()
              ..color = qColor.withValues(alpha: masterAlpha * fade)
              ..style = PaintingStyle.stroke
              ..strokeWidth = 5.0
              ..strokeCap = StrokeCap.round,
          )
          ..drawCircle(
            const Offset(71.0, 75.8),
            3.1,
            Paint()..color = qColor.withValues(alpha: masterAlpha * fade),
          );
      }
      if (fade < 0.99) {
        final core = 1.0 - fade;
        canvas.drawCircle(
          const Offset(71, 63),
          4.2,
          Paint()..color = qColor.withValues(alpha: 0.45 * core * masterAlpha),
        );
      }
    } else if (t < 1520) {
      final pulse = 0.38 + 0.18 * math.sin((t - 680) * 0.012);
      canvas.drawCircle(
        const Offset(71, 63),
        4.0,
        Paint()..color = qColor.withValues(alpha: pulse * masterAlpha),
      );
    } else {
      final strokeP = Curves.easeInOutCubic.transform(_span(t, 1520, 2040));
      if (strokeP > 0.005) {
        final sub = strokeP >= 0.999 ? _qCurvePath : _qMetric.extractPath(0, _qMetric.length * strokeP);
        // 描边期间柔和蓝色辉光衬底
        final trailGlow = math.sin(math.pi * _span(t, 1520, 2240));
        if (trailGlow > 0.02) {
          canvas.drawPath(
            sub,
            Paint()
              ..color = const Color(0xFF6EA0FF).withValues(alpha: 0.45 * trailGlow * masterAlpha)
              ..style = PaintingStyle.stroke
              ..strokeWidth = 8.5
              ..strokeCap = StrokeCap.round
              ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 2.6),
          );
        }
        canvas.drawPath(
          sub,
          Paint()
            ..color = qColor.withValues(alpha: masterAlpha)
            ..style = PaintingStyle.stroke
            ..strokeWidth = 5.0
            ..strokeCap = StrokeCap.round,
        );

        // 描边行进中的高亮流光笔尖（t=0.42 / 1806ms 正处描边中段高潮）
        if (strokeP < 0.995) {
          final tangent = _qMetric.getTangentForOffset(_qMetric.length * strokeP);
          if (tangent != null) {
            final tip = tangent.position;
            canvas
              ..drawCircle(
                tip,
                7.2,
                Paint()
                  ..shader = ui.Gradient.radial(
                    tip,
                    7.2,
                    [
                      _c.goldTop.withValues(alpha: 0.85 * masterAlpha),
                      qColor.withValues(alpha: 0.35 * masterAlpha),
                      qColor.withValues(alpha: 0),
                    ],
                    const [0.0, 0.48, 1.0],
                  ),
              )
              ..drawCircle(tip, 2.3, Paint()..color = Colors.white.withValues(alpha: masterAlpha));
          }
        }
      }

      // 问号圆点弹性点亮（2020–2250ms）
      final dotRaw = _span(t, 2010, 2250);
      if (dotRaw > 0) {
        final dotScale = Curves.easeOutBack.transform(dotRaw);
        canvas.drawCircle(
          const Offset(71.0, 75.8),
          3.1 * dotScale,
          Paint()..color = qColor.withValues(alpha: masterAlpha * _clamp01(dotRaw * 2.5)),
        );
      }
    }

    canvas.restore();
  }

  /// 右上角深海蓝 #14213D 胶囊 `ai` 小标（1960–2260ms 弹性点亮并定格保留）。
  void _paintAiPillBadge(Canvas canvas, double t, double masterAlpha) {
    final raw = _span(t, 1960, 2260);
    if (raw <= 0) return;
    final pop = Curves.easeOutBack.transform(raw);
    final alpha = masterAlpha * _clamp01(raw * 2.4);
    const pillCenter = Offset(92.0, 25.0);
    final pill = RRect.fromRectAndRadius(
      Rect.fromCenter(center: pillCenter, width: 24.4, height: 14.4),
      const Radius.circular(7.2),
    );

    canvas
      ..save()
      ..translate(pillCenter.dx, pillCenter.dy)
      ..scale(pop)
      ..translate(-pillCenter.dx, -pillCenter.dy);

    // 胶囊底色 #14213D + 细腻高光边
    canvas
      ..drawRRect(pill, Paint()..color = const Color(0xFF14213D).withValues(alpha: alpha))
      ..drawRRect(
        pill,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 0.75
          ..color = const Color(0xFF6B93FF).withValues(alpha: 0.45 * alpha),
      );

    // 纯矢量绘制精致 `ai` 字样（零字体依赖，任意字号锐利一致）
    final glyphPaint = Paint()
      ..color = Colors.white.withValues(alpha: alpha)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.55
      ..strokeCap = StrokeCap.round;

    // 字母 'a'：圆肚 + 右竖笔
    canvas
      ..drawCircle(const Offset(88.8, 25.9), 2.25, glyphPaint)
      ..drawLine(const Offset(91.05, 23.7), const Offset(91.05, 28.2), glyphPaint);

    // 字母 'i'：竖笔 + 暖阳金圆点
    canvas
      ..drawLine(const Offset(95.4, 24.2), const Offset(95.4, 28.2), glyphPaint)
      ..drawCircle(const Offset(95.4, 21.6), 1.15, Paint()..color = _c.goldTop.withValues(alpha: alpha));

    // 2250ms 点亮瞬间的金色星芒微闪
    final spark = math.sin(math.pi * _span(t, 2120, 2520));
    if (spark > 0.02) {
      canvas
        ..save()
        ..translate(95.4, 21.6)
        ..scale(3.6 * spark)
        ..drawPath(_diamondStar, Paint()..color = _c.goldTop.withValues(alpha: 0.75 * spark * alpha))
        ..restore();
    }

    canvas.restore();
  }

  /// 斜向镜面高光扫过圆角底板（2140–2740ms）。
  void _paintTileSpecularSweep(Canvas canvas, double t, double tileAlpha) {
    final sw = _span(t, 2140, 2740);
    if (sw <= 0 || sw >= 1 || tileAlpha <= 0.02) return;
    final x = -28.0 + 176.0 * Curves.easeInOutCubic.transform(sw);
    final peak = _c.sweepPeak * tileAlpha * math.sin(math.pi * sw);

    Paint band(double from, double to, double a) => Paint()
      ..shader = ui.Gradient.linear(
        Offset(from, 0),
        Offset(to, 0),
        [const Color(0x00FFFFFF), Color.fromRGBO(255, 255, 255, a), const Color(0x00FFFFFF)],
        const [0.0, 0.5, 1.0],
      );

    canvas
      ..save()
      ..clipPath(_tilePath)
      ..translate(x, 60)
      ..rotate(0.36)
      ..drawRect(const Rect.fromLTWH(-14, -90, 28, 180), band(-14, 14, peak))
      ..drawRect(const Rect.fromLTWH(-24, -90, 7, 180), band(-24, -17, peak * 0.48))
      ..restore();
  }

  /// 1740–2380ms 重聚时刻散发的克制双色星光粒子。
  void _paintStarlightMotes(Canvas canvas, Offset center, double t) {
    if (t < 1740 || t >= 2420) return;
    for (final (angle, r0, reach, delay, size, isStar, isGold) in _motes) {
      final p = _span(t, 1740 + delay, 2320 + delay);
      if (p <= 0 || p >= 1) continue;
      final e = Curves.easeOutCubic.transform(p);
      final dist = r0 + reach * e;
      final pos = center + Offset(math.cos(angle) * dist, math.sin(angle) * dist);
      final alpha = math.min(1.0, p / 0.15) * math.pow(1.0 - p, 1.5).toDouble();
      final color = (isGold ? _c.goldTop : _c.waveBlue).withValues(alpha: 0.85 * alpha);
      final curSize = size * (1.0 - 0.35 * e);
      if (isStar) {
        canvas
          ..save()
          ..translate(pos.dx, pos.dy)
          ..rotate(0.4 * e)
          ..scale(curSize * 1.45)
          ..drawPath(_diamondStar, Paint()..color = color)
          ..restore();
      } else {
        canvas.drawCircle(pos, curSize, Paint()..color = color);
      }
    }
  }

  /// 2320–4300ms 底部流光托线、品牌字标 `遇事不决，问问 Ai` 逐字上浮与 2900–3380ms 镜面流光。
  void _paintWordmarkLockup(Canvas canvas, double t) {
    // 柔和流光基线（2320ms 浮现，托举文字升起后于 3340ms 静谧隐去）
    final lineIn = Curves.easeInOutCubic.transform(_span(t, 2320, 2620));
    final lineOut = 1.0 - Curves.easeInOutCubic.transform(_span(t, 2980, 3360));
    final lineAlpha = lineIn * lineOut;
    if (lineAlpha > 0.01) {
      final half = 54.0 * lineIn;
      final c = _c.waveBlue.withValues(alpha: 0.45 * lineAlpha);
      canvas.drawLine(
        Offset(_cx - half, _wordmarkBaseline + 8),
        Offset(_cx + half, _wordmarkBaseline + 8),
        Paint()
          ..strokeWidth = 1.25
          ..strokeCap = StrokeCap.round
          ..shader = ui.Gradient.linear(
            Offset(_cx - half, 0),
            Offset(_cx + half, 0),
            [c.withValues(alpha: 0), c, c, c.withValues(alpha: 0)],
            const [0.0, 0.28, 0.72, 1.0],
          ),
      );
    }

    if (t < 2260) return;
    final letters = scene._letters;
    final totalWidth = letters.fold<double>(0, (sum, l) => sum + l.width);
    final sh = _span(t, 2900, 3700);
    final sheenX = sh > 0 && sh < 1
        ? _cx - totalWidth * 0.75 + Curves.easeInOutCubic.transform(sh) * totalWidth * 1.5
        : null;

    var x = _cx - totalWidth / 2;
    for (var i = 0; i < letters.length; i++) {
      final letter = letters[i];
      final startAt = 2280.0 + i * 72.0;
      if (_wordmarkText[i] != ' ') {
        final p = _span(t, startAt, startAt + 430.0);
        if (p > 0) {
          final ease = Curves.easeOutCubic.transform(p);
          final riseOffset = 14.0 * (1.0 - ease);
          final top =
              _wordmarkBaseline + riseOffset - letter.computeDistanceToActualBaseline(TextBaseline.alphabetic);
          final alpha = _clamp01(p * 2.2) * ease + (1 - ease) * _clamp01(p * 1.6);
          final clampedAlpha = _clamp01(alpha);

          if (clampedAlpha < 0.999) {
            canvas.saveLayer(
              Rect.fromLTWH(x - 3, top - 3, letter.width + 6, letter.height + 6),
              Paint()..color = Color.fromRGBO(0, 0, 0, clampedAlpha),
            );
          }
          if (sheenX != null) {
            canvas
              ..save()
              ..translate(x, top);
            scene._sheen(i, sheenX - x).paint(canvas, Offset.zero);
            canvas.restore();
          } else {
            letter.paint(canvas, Offset(x, top));
          }
          if (clampedAlpha < 0.999) canvas.restore();
        }
      }
      x += letter.width;
    }
  }

  @override
  bool shouldRepaint(WhalePainter old) => old.scene != scene || old.cover != cover || old.progress != progress;
}

/// 问问Ai 开机动画浅色与深色主题调色板（保持 `WhaleColours.light` / `WhaleColours.dark` 常量契约）。
class WhaleColours {
  const WhaleColours({
    required this.darkMode,
    required this.tileTop,
    required this.tileMid,
    required this.tileBottom,
    required this.tileShadow,
    required this.goldTop,
    required this.goldMid,
    required this.goldBottom,
    required this.waveBlue,
    required this.auraPeak,
    required this.sweepPeak,
    required this.sheen,
    required this.sheenMix,
  });

  final bool darkMode;
  final Color tileTop;
  final Color tileMid;
  final Color tileBottom;
  final Color tileShadow;
  final Color goldTop;
  final Color goldMid;
  final Color goldBottom;
  final Color waveBlue;
  final double auraPeak;
  final double sweepPeak;
  final Color sheen;
  final double sheenMix;

  static const light = WhaleColours(
    darkMode: false,
    tileTop: Color(0xFF3B66FF),
    tileMid: Color(0xFF2F5BFF),
    tileBottom: Color(0xFF1E40AF),
    tileShadow: Color(0x2E1D43C8),
    goldTop: Color(0xFFFFD859),
    goldMid: Color(0xFFFFC93C),
    goldBottom: Color(0xFFF5B118),
    waveBlue: Color(0xFF2F5BFF),
    auraPeak: 0.16,
    sweepPeak: 0.38,
    sheen: Color(0xFF2F5BFF),
    sheenMix: 0.52,
  );

  static const dark = WhaleColours(
    darkMode: true,
    tileTop: Color(0xFF3B66FF),
    tileMid: Color(0xFF2F5BFF),
    tileBottom: Color(0xFF1E40AF),
    tileShadow: Color(0x66060B19),
    goldTop: Color(0xFFFFDF70),
    goldMid: Color(0xFFFFC93C),
    goldBottom: Color(0xFFF5B118),
    waveBlue: Color(0xFF6B93FF),
    auraPeak: 0.22,
    sweepPeak: 0.44,
    sheen: Color(0xFF9BB8FF),
    sheenMix: 0.72,
  );
}
"""


def patch_launch_logo_animation(repo_root: Path) -> None:
    """将默认 4.3s 开机动画幂等重塑为「问问Ai 双气泡 Logo 版」（保持 4300ms 与 WhalePainter 签名兼容）。"""
    wp_dart = repo_root / "app" / "lib" / "ui" / "launch" / "whale_painter.dart"
    if wp_dart.is_file():
        wp_dart.write_text(WENWEN_LAUNCH_PAINTER_DART, encoding="utf-8")


def replace_ohos_and_ios_icons(repo_root: Path, muse_bank: dict[str, list[Image.Image]]) -> None:
    """同步生成鸿蒙 start_icon/分层桌面图标/桌宠小组件图与 iOS LaunchIcon*/AppIcon*，消除上游鲸鱼残留。"""
    # 1) 鸿蒙 entry/src/main/resources/base/media/
    ohos_media = repo_root / "app" / "ohos" / "entry" / "src" / "main" / "resources" / "base" / "media"
    if ohos_media.is_dir():
        # start_icon.png: 648×648 RGBA 画布居中放置 540×540 圆角方案 C 图块（与 LaunchPlugin.ets 160vp 几何严格对齐）
        start_icon_path = ohos_media / "start_icon.png"
        if start_icon_path.is_file():
            canvas_648 = Image.new("RGBA", (648, 648), (0, 0, 0, 0))
            tile_540 = render_scheme_c(540, with_bg=True, circle_mask=False, variant="")
            canvas_648.alpha_composite(tile_540, (54, 54))
            _save_if_pixels_differ(canvas_648, start_icon_path, format="PNG", optimize=True)

        icon_192 = ohos_media / "icon.png"
        if icon_192.is_file():
            _save_if_pixels_differ(render_scheme_c(192, with_bg=True, circle_mask=False, variant=""), icon_192, format="PNG", optimize=True)

        fg_1024 = ohos_media / "foreground.png"
        if fg_1024.is_file():
            _save_if_pixels_differ(render_scheme_c(1024, with_bg=False, variant=""), fg_1024, format="PNG", optimize=True)

        bg_1024 = ohos_media / "background.png"
        if bg_1024.is_file():
            _save_if_pixels_differ(render_gradient_bg(1024, variant=""), bg_1024, format="PNG", optimize=True)

        widget_map = {
            "companion_widget_idle.png": muse_bank["idle"][0],
            "companion_widget_happy.png": muse_bank["happy"][2],
            "companion_widget_sleeping.png": muse_bank["sleep"][2],
        }
        for dst_name, frame_img in widget_map.items():
            dst = ohos_media / dst_name
            if dst.is_file():
                _save_if_pixels_differ(render_muse_cell(frame_img, 240, 240), dst, format="PNG", optimize=True)

    # 2) 鸿蒙 AppScope/resources/base/media/ 四套分层桌面图标
    ohos_scope_media = repo_root / "app" / "ohos" / "AppScope" / "resources" / "base" / "media"
    if ohos_scope_media.is_dir():
        for prefix, variant in [("", ""), ("night_", "_night"), ("frost_", "_frost"), ("ink_", "_ink")]:
            bg_file = ohos_scope_media / f"{prefix}background.png"
            fg_file = ohos_scope_media / f"{prefix}foreground.png"
            if bg_file.is_file():
                _save_if_pixels_differ(render_gradient_bg(1024, variant=variant), bg_file, format="PNG", optimize=True)
            if fg_file.is_file():
                _save_if_pixels_differ(render_scheme_c(1024, with_bg=False, variant=variant), fg_file, format="PNG", optimize=True)

    # 3) iOS Runner/Assets.xcassets 启动图标（512×512 满铺无透明 RGB）与桌面图标（1024×1024 满铺无透明 RGB）
    xcassets = repo_root / "app" / "ios" / "Runner" / "Assets.xcassets"
    if xcassets.is_dir():
        ios_variants = [
            ("Mist", "", "AppIcon.appiconset/AppIcon-1024.png"),
            ("Night", "_night", "AppIconNight.appiconset/AppIconNight-1024.png"),
            ("Frost", "_frost", "AppIconFrost.appiconset/AppIconFrost-1024.png"),
            ("Ink", "_ink", "AppIconInk.appiconset/AppIconInk-1024.png"),
        ]
        for label, variant, app_icon_rel in ios_variants:
            launch_png = xcassets / f"LaunchIcon{label}.imageset" / f"LaunchIcon{label}.png"
            if launch_png.is_file():
                _save_if_pixels_differ(
                    render_scheme_c(512, with_bg=True, variant=variant, full_bleed=True),
                    launch_png,
                    format="PNG",
                    optimize=True,
                )
            app_png = xcassets / app_icon_rel
            if app_png.is_file():
                _save_if_pixels_differ(
                    render_scheme_c(1024, with_bg=True, variant=variant, full_bleed=True),
                    app_png,
                    format="PNG",
                    optimize=True,
                )


def patch_app_icon_picker(repo_root: Path) -> None:
    """将设置 -> 外观 -> 桌面图标选择器中的预览图同步支持 4 款差异化配色。"""
    picker = repo_root / "app" / "lib" / "ui" / "settings" / "appearance" / "app_icon_picker.dart"
    if not picker.is_file():
        return
    txt = picker.read_text(encoding="utf-8")
    txt = txt.replace("import '../../shell/brand_glyph.g.dart';\n", "")
    txt = re.sub(
        r"AppIcon\.mist => const AppIconArt\._\([^\n]+",
        "AppIcon.mist => const AppIconArt._(Color(0xFF3B66FF), Color(0xFF1E40AF), AppIconGlyph.glassDark),",
        txt,
    )
    new_painter_block = """    // 绘制方案 C 的 4 款差异化桌面图标皮肤预览（108 网格下按 0.82 居中缩放，与自适应图标前景层严格一致）
    final isFrost = icon == AppIcon.frost;
    final isInk = icon == AppIcon.ink;
    final leftColor = isFrost ? const Color(0xFF2F5BFF) : const Color(0xFFFFCC40);
    final lineColor = isFrost ? const Color(0xFFFFFFFF) : const Color(0xFF14213D);
    final rightColor = isFrost ? const Color(0xFFFFCC40) : const Color(0xFFFFFFFF);
    final qColor = isFrost
        ? const Color(0xFF14213D)
        : isInk
        ? const Color(0xFF181A20)
        : const Color(0xFF2F5BFF);
    canvas
      ..save()
      ..translate(54, 54)
      ..scale(0.738)
      ..translate(-60, -60);
    final pLeft = Paint()..color = leftColor;
    canvas.drawRRect(RRect.fromRectAndRadius(const Rect.fromLTWH(24, 24, 50, 38), const Radius.circular(13)), pLeft);
    canvas.drawPath(Path()..moveTo(24, 50)..lineTo(39, 61)..lineTo(25.5, 70)..close(), pLeft);
    final lineP = Paint()..color = lineColor..style = PaintingStyle.stroke..strokeWidth = 4.5..strokeCap = StrokeCap.round;
    canvas.drawLine(const Offset(36, 39), const Offset(60, 39), lineP);
    canvas.drawLine(const Offset(36, 48.5), const Offset(50, 48.5), lineP);
    final pRight = Paint()..color = rightColor;
    canvas.drawRRect(RRect.fromRectAndRadius(const Rect.fromLTWH(46, 43, 50, 40), const Radius.circular(13)), pRight);
    canvas.drawPath(Path()..moveTo(74, 82)..lineTo(85, 82)..lineTo(90.5, 92.5)..close(), pRight);
    final qPaint = Paint()..color = qColor..style = PaintingStyle.stroke..strokeWidth = 5.0..strokeCap = StrokeCap.round;
    final qPath = Path()..moveTo(64.5, 57.5)..cubicTo(64.5, 51.5, 77.5, 51.5, 77.5, 58.5)..cubicTo(77.5, 63.2, 71.0, 63.5, 71.0, 68.5);
    canvas.drawPath(qPath, qPaint);
    canvas.drawCircle(const Offset(71.0, 75.8), 3.1, Paint()..color = qColor);
    canvas.restore();
"""
    txt = re.sub(
        r"    (?:switch \(art\.glyph\) \{|// 绘制).*?(?=    canvas\n      \.\.restore\(\))",
        new_painter_block,
        txt,
        flags=re.DOTALL,
    )
    picker.write_text(txt, encoding="utf-8")


def apply_deep_cleanups_and_1_to_6_enhancements(root: Path, args) -> None:
    """落实欢迎页重构、原作者净化 + 1～6 项深水区体验升级。"""
    # 0️⃣ 极简欢迎页 WelcomePage 与纯净 AboutPage
    (root / "app/lib/ui/onboarding/welcome_page.dart").write_text(CLEAN_WELCOME_PAGE_DART, encoding="utf-8")
    (root / "app/lib/ui/settings/about_page.dart").write_text(CLEAN_ABOUT_PAGE_DART, encoding="utf-8")

    # 1️⃣ 【视觉统一】将默认主题色 mist 升级为鲜亮明快的「问问蓝 (#2F5BFF)」
    acc_dart = root / "app/lib/ui/theme/accent.dart"
    if acc_dart.is_file():
        atxt = acc_dart.read_text(encoding="utf-8")
        new_mist = """  static const mist = AppAccent(
    id: 'mist',
    seed: Color(0xFF2F5BFF),
    pressed: Color(0xFF1E44D8),
    container: Color(0xFFDCE5FF),
    onContainer: Color(0xFF142868),
    bubble: Color(0xFFD8E3FF),
    glow: Color(0xFF9BB6FF),
    seedDark: Color(0xFF7B9CFF),
    pressedDark: Color(0xFF6488F5),
    onSeedDark: Color(0xFF0C1838),
    containerDark: Color(0xFF24366E),
    onContainerDark: Color(0xFFDCE5FF),
    bubbleDark: Color(0xFF222C4A),
    glowDark: Color(0xFF4262B8),
    tintHue: NeutralTones.baseHue,
    tintChroma: 1.05,
    haze: Color(0xFFFFEAB3),
    hazeDark: Color(0xFF4A412A),
  );"""
        atxt = re.sub(
            r"  static const mist = AppAccent\(.*?\n  \);",
            new_mist,
            atxt,
            flags=re.DOTALL,
        )
        acc_dart.write_text(atxt, encoding="utf-8")

    # 2️⃣ 永久关闭半小时求 Star 弹窗 & 净社区页 & 分享二维码指向官网 & 隐藏第三方署名
    sp_dart = root / "app/lib/state/star_prompt.dart"
    if sp_dart.is_file():
        stxt = sp_dart.read_text(encoding="utf-8")
        stxt = stxt.replace("import '../update/update_config.dart' show updateRepo;\n", "")
        stxt = re.sub(
            r"final starPromptGateProvider = Provider<bool>\(\(ref\) => [^)]+\);",
            "final starPromptGateProvider = Provider<bool>((ref) => false);",
            stxt,
        )
        stxt = re.sub(
            r"final starProjectPage = Uri\.https\([^)]+\);",
            f"final starProjectPage = Uri.https('{args.domain}', '/');",
            stxt,
        )
        sp_dart.write_text(stxt, encoding="utf-8")

    fc_dart = root / "app/lib/ui/features/feature_catalog.dart"
    if fc_dart.is_file():
        ftxt = fc_dart.read_text(encoding="utf-8")
        ftxt = re.sub(
            r"Widget communityPage\(\) =>\s*\n?\s*Builder\([^\n]+;",
            "Widget communityPage() => const CommunityPage();",
            ftxt,
        )
        fc_dart.write_text(ftxt, encoding="utf-8")

    cs_dart = root / "app/lib/state/community_state.dart"
    if cs_dart.is_file():
        ctxt = cs_dart.read_text(encoding="utf-8")
        ctxt = ctxt.replace("import '../update/update_config.dart' show updateRepo;\n", "")
        ctxt = ctxt.replace("const _feedDefine = String.fromEnvironment('DSH_COMMUNITY_FEED');\n\n", "")
        ctxt = re.sub(
            r"CommunitySource\? _selfHosted\(String url\) => switch \(Uri\.tryParse\(url\)\) \{\n.*?\n\};\n\n",
            "",
            ctxt,
            flags=re.DOTALL,
        )
        ctxt = re.sub(
            r"List<CommunitySource> defaultCommunitySources\(\) => \[[^\]]+\];",
            "List<CommunitySource> defaultCommunitySources() => const [];",
            ctxt,
            flags=re.DOTALL,
        )
        cs_dart.write_text(ctxt, encoding="utf-8")

    (root / "app/assets/community/community.json").write_text(CLEAN_COMMUNITY_JSON, encoding="utf-8")

    pm_dart = root / "app/lib/state/plugins/plugin_market.dart"
    if pm_dart.is_file():
        pmtxt = pm_dart.read_text(encoding="utf-8")
        pmtxt = pmtxt.replace("LocalizedText.plain('go.chimneys.ai')", f"LocalizedText.plain('{args.domain}')")
        pmtxt = pmtxt.replace("LocalizedText.plain('go.dshtui.com')", f"LocalizedText.plain('{args.domain}')")
        pm_dart.write_text(pmtxt, encoding="utf-8")

    sc_dart = root / "app/lib/ui/share/share_content.dart"
    if sc_dart.is_file():
        sctxt = sc_dart.read_text(encoding="utf-8")
        sctxt = sctxt.replace("import '../../update/update_config.dart' show updateRepo;\n", "")
        sctxt = re.sub(
            r"const dshGoProjectUrl = '[^']+';",
            f"const dshGoProjectUrl = 'https://{args.domain}';",
            sctxt,
        )
        sc_dart.write_text(sctxt, encoding="utf-8")

    rv_dart = root / "app/lib/share_code/replay_viewer.g.dart"
    if rv_dart.is_file():
        rvtxt = rv_dart.read_text(encoding="utf-8")
        rvtxt = rvtxt.replace("https://github.com/ccch1mneyyy/dsh-go/releases/latest", f"https://{args.domain}")
        rvtxt = re.sub(
            r'<svg class="whale"[^>]*>.*?</svg>',
            WENWEN_TILE_SVG.strip().replace('<svg ', '<svg class="whale" width="24" height="24" '),
            rvtxt,
            flags=re.DOTALL,
        )
        rvtxt = rvtxt.replace("手机上的 DSH · 扫码安装", f"手机上的 {args.app_name} · 扫码获取")
        rv_dart.write_text(rvtxt, encoding="utf-8")

    for svg_rel in [
        "app/assets/brand/tile.svg",
        "app/assets/brand/glyph-light.svg",
        "app/assets/brand/glyph-dark.svg",
        "site/share/favicon.svg",
    ]:
        sp = root / svg_rel
        if sp.is_file():
            sp.write_text(WENWEN_TILE_SVG, encoding="utf-8")

    mono_svg = root / "app/assets/brand/glyph-mono.svg"
    if mono_svg.is_file():
        mono_svg.write_text(WENWEN_MONO_SVG, encoding="utf-8")

    share_idx = root / "site/share/index.html"
    if share_idx.is_file():
        stxt = share_idx.read_text(encoding="utf-8")
        stxt = re.sub(r"<svg[^>]*>.*?</svg>", WENWEN_TILE_SVG.strip(), stxt, count=1, flags=re.DOTALL)
        stxt = stxt.replace("DSH Go", args.app_name).replace("dsh-Go", args.app_name).replace("DSH", args.app_name)
        share_idx.write_text(stxt, encoding="utf-8")

    fp_kt = root / "app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/files/FilesPlugin.kt"
    if fp_kt.is_file():
        fptxt = fp_kt.read_text(encoding="utf-8")
        fptxt = fptxt.replace('private const val SUBDIR = "DSH-Go"', 'private const val SUBDIR = "WenWenAi"')
        fp_kt.write_text(fptxt, encoding="utf-8")

    mp_kt = root / "app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/media/MediaPlugin.kt"
    if mp_kt.is_file():
        mptxt = mp_kt.read_text(encoding="utf-8")
        mptxt = mptxt.replace('"DSH_${System.currentTimeMillis()}', '"WenWen_${System.currentTimeMillis()}')
        mp_kt.write_text(mptxt, encoding="utf-8")

    art_dart = root / "app/lib/state/artifacts.dart"
    if art_dart.is_file():
        atxt = art_dart.read_text(encoding="utf-8")
        atxt = atxt.replace("Download/DSH-Go", "Download/WenWenAi")
        art_dart.write_text(atxt, encoding="utf-8")

    rc_dart = root / "app/lib/ui/remote/relay_credit.dart"
    if rc_dart.is_file():
        rctxt = rc_dart.read_text(encoding="utf-8")
        for unused_imp in [
            "import 'dart:math' as math;\n",
            "import 'dart:ui' as ui;\n",
            "import 'package:flutter/rendering.dart';\n",
            "import '../theme/app_icons.dart';\n",
        ]:
            rctxt = rctxt.replace(unused_imp, "")
        rctxt = re.sub(
            r"@override\s+Widget build\(BuildContext context\)\s*\{.*",
            "@override\n  Widget build(BuildContext context) => const SizedBox.shrink();\n}\n",
            rctxt,
            flags=re.DOTALL,
        )
        rc_dart.write_text(rctxt, encoding="utf-8")

    ts_groups = root / "app/lib/ui/settings/appearance/theme_studio_groups.dart"
    if ts_groups.is_file():
        tstxt = ts_groups.read_text(encoding="utf-8")
        new_tstxt = tstxt.replace(
            "(ThemeHeroStyle.whale, _t('鲸尾', 'Whale')),",
            "(ThemeHeroStyle.whale, _t('伴侣', 'Mascot')),",
        )
        if new_tstxt != tstxt:
            ts_groups.write_text(new_tstxt, encoding="utf-8")

    se_dart = root / "app/lib/ui/share/share_export.dart"
    if se_dart.is_file():
        setxt = se_dart.read_text(encoding="utf-8")
        new_setxt = setxt.replace("'dsh-go-${t.year}", "'wenwen-ai-${t.year}")
        if new_setxt != setxt:
            se_dart.write_text(new_setxt, encoding="utf-8")

    for share_test_rel in [
        "app/test/share/share_image_save_source_test.dart",
        "app/test/share/share_panel_test.dart",
    ]:
        stf = root / share_test_rel
        if stf.is_file():
            stftxt = stf.read_text(encoding="utf-8")
            new_stftxt = stftxt.replace("'dsh-go-20261024-153012.png'", "'wenwen-ai-20261024-153012.png'")
            if new_stftxt != stftxt:
                stf.write_text(new_stftxt, encoding="utf-8")

    spn_dart = root / "app/lib/ui/share/share_panel.dart"
    if spn_dart.is_file():
        spntxt = spn_dart.read_text(encoding="utf-8")
        new_spntxt = spntxt.replace(
            "app: 'dsh-go ${AppInfo.version.split('+').first}',",
            "app: '${AppInfo.name} ${AppInfo.version.split('+').first}',",
        )
        if new_spntxt != spntxt:
            spn_dart.write_text(new_spntxt, encoding="utf-8")

    # 4️⃣ 【分享与唤醒协议】导出后缀改为 .wenwen，同时支持 wenwen:// 与 dshgo:// 唤醒协议
    sn_kt = root / "app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/share/ShareNames.kt"
    if sn_kt.is_file():
        sntxt = sn_kt.read_text(encoding="utf-8")
        sntxt = sntxt.replace('const val SHARE_CODE_EXTENSION = "dshgo"', 'const val SHARE_CODE_EXTENSION = "wenwen"')
        sn_kt.write_text(sntxt, encoding="utf-8")

    sc_codec = root / "app/lib/share_code/share_codec.dart"
    if sc_codec.is_file():
        codectxt = sc_codec.read_text(encoding="utf-8")
        codectxt = codectxt.replace("const shareFileExtension = 'dshgo';", "const shareFileExtension = 'wenwen';")
        sc_codec.write_text(codectxt, encoding="utf-8")

    so_dart = root / "app/lib/ui/share_code/share_out.dart"
    if so_dart.is_file():
        sotxt = so_dart.read_text(encoding="utf-8")
        sotxt = sotxt.replace("dsh-go-profile-", "wenwen-profile-").replace("dsh-go-plugin-", "wenwen-plugin-")
        so_dart.write_text(sotxt, encoding="utf-8")

    si_dart = root / "app/lib/links/share_intake.dart"
    if si_dart.is_file():
        sitxt = si_dart.read_text(encoding="utf-8")
        if "endsWith('.dshgo')" not in sitxt:
            sitxt = sitxt.replace(
                "name.toLowerCase().endsWith('.$shareFileExtension')",
                "(name.toLowerCase().endsWith('.$shareFileExtension') || name.toLowerCase().endsWith('.dshgo'))",
            )
            si_dart.write_text(sitxt, encoding="utf-8")

    sch_dart = root / "app/lib/ui/share_code/share_code_host.dart"
    if sch_dart.is_file():
        schtxt = sch_dart.read_text(encoding="utf-8")
        if "registerFileHandler('dshgo'" not in schtxt:
            schtxt = schtxt.replace(
                "..add(router.registerFileHandler(shareFileExtension, _file));",
                "..add(router.registerFileHandler(shareFileExtension, _file))\n      ..add(router.registerFileHandler('dshgo', _file));",
            )
            sch_dart.write_text(schtxt, encoding="utf-8")

    lp_kt = root / "app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/links/LinksPlugin.kt"
    if lp_kt.is_file():
        lptxt = lp_kt.read_text(encoding="utf-8")
        lptxt = lptxt.replace(
            'SCHEME, "https", "http" -> deliver(mapOf("uri" to data.toString()))',
            'SCHEME, "wenwen", "https", "http" -> deliver(mapOf("uri" to data.toString().replaceFirst(Regex("^wenwen://"), "dshgo://")))',
        )
        lp_kt.write_text(lptxt, encoding="utf-8")

    manifest_xml = root / "app/android/app/src/main/AndroidManifest.xml"
    if manifest_xml.is_file():
        mtxt = manifest_xml.read_text(encoding="utf-8")
        if '<data android:scheme="wenwen" />' not in mtxt:
            mtxt = mtxt.replace(
                '<data android:scheme="dshgo" />',
                '<data android:scheme="dshgo" />\n                <data android:scheme="wenwen" />',
            )
            manifest_xml.write_text(mtxt, encoding="utf-8")

    # 5️⃣ 【内置终端体验】首次打开内置终端时打印彩色欢迎横幅
    ts_dart = root / "app/lib/state/terminal_state.dart"
    if ts_dart.is_file():
        tstxt = ts_dart.read_text(encoding="utf-8")
        old_emu = "    if (screen != null && screen.isNotEmpty) terminal.write(screen);"
        new_emu = (
            "    if (screen != null && screen.isNotEmpty) {\n"
            "      terminal.write(screen);\n"
            "    } else {\n"
            "      terminal.write('\\x1b[1;34m⚡ 问问Ai Linux Workstation\\x1b[0m \\x1b[33m(Ubuntu 24.04 · Node.js 24)\\x1b[0m — \\x1b[4;36mhttps://wenwenai.cn\\x1b[0m\\r\\n');\n"
            "    }"
        )
        if "问问Ai Linux Workstation" not in tstxt:
            tstxt = tstxt.replace(old_emu, new_emu)
            ts_dart.write_text(tstxt, encoding="utf-8")

    # 6️⃣ 【精简首次开机引导】跳过繁琐的「选外观」步骤，直接使用精心调校的问问蓝主题进入权限与连接步骤
    rg_dart = root / "app/lib/ui/shell/root_gate.dart"
    if rg_dart.is_file():
        rgtxt = rg_dart.read_text(encoding="utf-8")
        rgtxt = rgtxt.replace(
            "unawaited(_prefs.setSetupStep(SetupStep.appearance));\n    _startUnpack();\n    _goTo(OnboardingStep.appearance);",
            "unawaited(_prefs.setSetupStep(SetupStep.access));\n    _startUnpack();\n    _goTo(OnboardingStep.access);",
        )
        rg_dart.write_text(rgtxt, encoding="utf-8")

    ob_dart = root / "app/lib/ui/onboarding/onboarding_flow.dart"
    if ob_dart.is_file():
        obtxt = ob_dart.read_text(encoding="utf-8")
        obtxt = obtxt.replace(
            "? const [OnboardingStep.runtime, OnboardingStep.appearance, OnboardingStep.access, OnboardingStep.apiKey]",
            "? const [OnboardingStep.runtime, OnboardingStep.access, OnboardingStep.apiKey]",
        )
        ob_dart.write_text(obtxt, encoding="utf-8")

    # 7️⃣ 【隐私闭环】彻底关闭正式版向上游 go.chimneys.ai 发送使用统计与前台日活上报
    usage_net_dart = root / "app/lib/usage/usage_net.dart"
    if usage_net_dart.is_file():
        untxt = usage_net_dart.read_text(encoding="utf-8")
        new_untxt = untxt.replace("import 'package:flutter/foundation.dart';\n", "")
        new_untxt = re.sub(
            r"static bool active = [^;]+;",
            "static bool active = false;",
            new_untxt,
        )
        if new_untxt != untxt:
            usage_net_dart.write_text(new_untxt, encoding="utf-8")

    usage_stats_test = root / "app/test/usage/usage_stats_test.dart"
    if usage_stats_test.is_file():
        usttxt = usage_stats_test.read_text(encoding="utf-8")
        if "default build keeps UsageBuild.active off" not in usttxt:
            anchor = "  tearDown(() => UsageBuild.active = wasActive);\n"
            addition = (
                anchor
                + "\n  test('default build keeps UsageBuild.active off and sends nothing on Android', () async {\n"
                + "    expect(wasActive, isFalse);\n"
                + "    UsageBuild.active = false;\n"
                + "    now = DateTime.utc(2026, 10, 28, 9);\n"
                + "    final c = await start(platform: 'android');\n"
                + "    expect(resume, isNull);\n"
                + "    expect(c.usage.observesDaily, isFalse);\n"
                + "    await c.count(UsageCount.turns, 2);\n"
                + "    c.usage.chatLogUsage({'inputTokens': 123}, local: false);\n"
                + "    now = now.add(const Duration(days: 1));\n"
                + "    await c.usage.foreground();\n"
                + "    await c.usage.send();\n"
                + "    expect(http.requests, isEmpty);\n"
                + "    expect(http.urls, isEmpty);\n"
                + "  });\n"
            )
            new_usttxt = usttxt.replace(anchor, addition, 1)
            if new_usttxt != usttxt:
                usage_stats_test.write_text(new_usttxt, encoding="utf-8")

    # 8️⃣ 【插件市场收口】保留可用后端源，隐藏跳往上游仓库的「提交插件」入口
    market_tab_dart = root / "app/lib/ui/plugins/market_tab.dart"
    if market_tab_dart.is_file():
        mttxt = market_tab_dart.read_text(encoding="utf-8")
        new_mttxt = mttxt.replace("import 'package:url_launcher/url_launcher.dart';\n", "")
        new_mttxt = new_mttxt.replace("        const SliverToBoxAdapter(child: _SubmitPlugin()),\n", "")
        new_mttxt = re.sub(
            r"/// The market repository's submission guide[\s\S]*?class _SubmitPlugin extends StatelessWidget \{[\s\S]*?\n\}\n\n",
            "",
            new_mttxt,
        )
        if new_mttxt != mttxt:
            market_tab_dart.write_text(new_mttxt, encoding="utf-8")

    market_test_dart = root / "app/test/plugins/market_official_test.dart"
    if market_test_dart.is_file():
        mottest = market_test_dart.read_text(encoding="utf-8")
        new_mottest = mottest.replace("import 'package:flutter/services.dart';\n", "")
        new_mottest = (
            new_mottest.replace("'适配 DSH Go'", f"'适配 {args.app_name}'")
            .replace("'需要 DSH Go 9.0.0 或更高版本'", f"'需要 {args.app_name} 9.0.0 或更高版本'")
            .replace("'需要 DSH Go'", f"'需要 {args.app_name}'")
        )
        new_mottest = re.sub(
            r"    testWidgets\('提交插件 opens the submission guide', \(tester\) async \{[\s\S]*?expect\(Uri\.decodeComponent\(Uri\.parse\(launched\.single! as String\)\.fragment\), '提交插件'\);\n    \}\);",
            (
                "    testWidgets('提交插件 entry is hidden from the market page', (tester) async {\n"
                "      await pumpScreen(tester);\n"
                "      await tester.scrollUntilVisible(find.widgetWithText(MarketCard, '危险命令审批'), 200, scrollable: page);\n"
                "      await tester.drag(page, const Offset(0, -600));\n"
                "      await tester.pumpAndSettle();\n"
                "      expect(find.text('提交插件'), findsNothing);\n"
                "    });"
            ),
            new_mottest,
        )
        if new_mottest != mottest:
            market_test_dart.write_text(new_mottest, encoding="utf-8")


def build_web_rebrand_js(app_name: str, slogan: str, domain: str) -> str:
    return f"""
  // WENWEN_WEB_BRAND_PATCH
  if (!window.__wenwenWebRebrand) {{
    window.__wenwenWebRebrand = true;
    var WW_SVG_NS = 'http://www.w3.org/2000/svg';
    var wwUid = 0;

    function ensureCloakStyle() {{
      if (!document.head || document.getElementById('wenwen-web-cloak')) return;
      var st = document.createElement('style');
      st.id = 'wenwen-web-cloak';
      st.textContent =
        '[class*="_fishHitbox"] svg:not([data-wenwen-logo]),' +
        'svg[class*="_fish"]:not([data-wenwen-logo]),' +
        '[data-slot="sidebar"] [class*="_brand"] svg:not([data-wenwen-logo]) {{ opacity: 0 !important; }}' +
        '[class*="_fishHitbox"] svg[data-wenwen-logo],' +
        'svg[class*="_fish"][data-wenwen-logo] {{ opacity: 1 !important; transition: transform 0.25s ease; }}';
      document.head.appendChild(st);
    }}

    function wwEl(tag, attrs, text) {{
      var el = document.createElementNS(WW_SVG_NS, tag);
      if (attrs) {{
        for (var k in attrs) {{
          if (Object.prototype.hasOwnProperty.call(attrs, k)) el.setAttribute(k, attrs[k]);
        }}
      }}
      if (text != null) el.textContent = text;
      return el;
    }}

    function buildWenWenMarkNodes(scale, tx, ty) {{
      var uid = ++wwUid;
      var bgId = 'ww-bg-' + uid;
      var gdId = 'ww-gd-' + uid;
      var defs = wwEl('defs');
      var bgG = wwEl('linearGradient', {{ id: bgId, x1: '0', y1: '0', x2: '120', y2: '120', gradientUnits: 'userSpaceOnUse' }});
      bgG.appendChild(wwEl('stop', {{ offset: '0%', 'stop-color': '#3B66FF' }}));
      bgG.appendChild(wwEl('stop', {{ offset: '100%', 'stop-color': '#1E40AF' }}));
      var gdG = wwEl('linearGradient', {{ id: gdId, x1: '24', y1: '24', x2: '74', y2: '62', gradientUnits: 'userSpaceOnUse' }});
      gdG.appendChild(wwEl('stop', {{ offset: '0%', 'stop-color': '#FFD859' }}));
      gdG.appendChild(wwEl('stop', {{ offset: '100%', 'stop-color': '#F5B118' }}));
      defs.appendChild(bgG);
      defs.appendChild(gdG);
      var g = wwEl('g', {{ transform: 'translate(' + tx + ' ' + ty + ') scale(' + scale + ')' }});
      g.appendChild(wwEl('rect', {{ x: '0', y: '0', width: '120', height: '120', rx: '28', fill: 'url(#' + bgId + ')' }}));
      g.appendChild(wwEl('rect', {{ x: '24', y: '24', width: '50', height: '38', rx: '13', fill: 'url(#' + gdId + ')' }}));
      g.appendChild(wwEl('path', {{ d: 'M24 50 L39 61 L25.5 70 Z', fill: 'url(#' + gdId + ')' }}));
      g.appendChild(wwEl('line', {{ x1: '36', y1: '39', x2: '60', y2: '39', stroke: '#14213D', 'stroke-width': '4.5', 'stroke-linecap': 'round' }}));
      g.appendChild(wwEl('line', {{ x1: '36', y1: '48.5', x2: '50', y2: '48.5', stroke: '#14213D', 'stroke-width': '4.5', 'stroke-linecap': 'round' }}));
      g.appendChild(wwEl('rect', {{ x: '46', y: '43', width: '50', height: '40', rx: '13', fill: '#FFFFFF' }}));
      g.appendChild(wwEl('path', {{ d: 'M74 82 L85 82 L90.5 92.5 Z', fill: '#FFFFFF' }}));
      g.appendChild(wwEl('path', {{ d: 'M64.5 57.5 C64.5 51.5 77.5 51.5 77.5 58.5 C77.5 63.2 71 63.5 71 68.5', fill: 'none', stroke: '#2F5BFF', 'stroke-width': '5', 'stroke-linecap': 'round' }}));
      g.appendChild(wwEl('circle', {{ cx: '71', cy: '75.8', r: '3.1', fill: '#2F5BFF' }}));
      return [defs, g];
    }}

    function isWordmarkNameOnly(svg) {{
      var vb = (svg.getAttribute('viewBox') || '').trim();
      if (vb === '26 0 156 24') return true;
      var brand = svg.closest && svg.closest('[class*="_brand"]');
      if (brand) {{
        var all = brand.querySelectorAll('svg');
        if (all.length > 1 && all[0] !== svg) return true;
      }}
      return false;
    }}

    function isDeepSeekWordmark(svg) {{
      var vb = (svg.getAttribute('viewBox') || '').trim();
      if (vb === '0 0 182 24' || vb === '26 0 156 24') return true;
      return !!(svg.querySelector && (svg.querySelector('#dsh-wordmark-whale-clip') || svg.querySelector('clipPath[id*="wordmark-whale"]')));
    }}

    function isDeepSeekWhale(svg) {{
      var cls = svg.getAttribute('class') || '';
      if (cls.indexOf('_fish') !== -1) return true;
      if (svg.closest && svg.closest('[class*="_fishHitbox"]')) return true;
      if (svg.closest && svg.closest('[data-slot="sidebar"] [class*="_brand"]') && !isDeepSeekWordmark(svg)) return true;
      if (!svg.querySelectorAll) return false;
      var paths = svg.querySelectorAll('path');
      for (var i = 0; i < paths.length; i++) {{
        var d = paths[i].getAttribute('d') || '';
        if (
          d.indexOf('M23.058') === 0 ||
          d.indexOf('M22.403') === 0 ||
          d.indexOf('M23.271') === 0 ||
          d.indexOf('M48.835') === 0 ||
          d.indexOf('M41.533') === 0 ||
          d.indexOf('9.799Z') !== -1 ||
          d.indexOf('9.79893Z') !== -1
        ) return true;
      }}
      return false;
    }}

    function replaceSvgLogo(svg, mode) {{
      svg.setAttribute('data-wenwen-logo', '1');
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      if (mode === 'name-only') {{
        svg.setAttribute('viewBox', '0 0 116 24');
        svg.setAttribute('width', '88');
        svg.setAttribute('height', '24');
        svg.appendChild(wwEl('text', {{
          x: '2',
          y: '17.5',
          fill: 'currentColor',
          'font-size': '15.5',
          'font-weight': '700',
          'font-family': 'system-ui, -apple-system, PingFang SC, MiSans, HarmonyOS Sans, sans-serif',
          'letter-spacing': '0.3'
        }}, '{app_name}'));
      }} else if (mode === 'wordmark-full') {{
        svg.setAttribute('viewBox', '0 0 150 24');
        var parts = buildWenWenMarkNodes(0.1833, 1, 1);
        svg.appendChild(parts[0]);
        svg.appendChild(parts[1]);
        svg.appendChild(wwEl('text', {{
          x: '29',
          y: '17.5',
          fill: 'currentColor',
          'font-size': '15',
          'font-weight': '700',
          'font-family': 'system-ui, -apple-system, PingFang SC, MiSans, HarmonyOS Sans, sans-serif',
          'letter-spacing': '0.3'
        }}, '{app_name}'));
      }} else {{
        svg.setAttribute('viewBox', '0 0 120 120');
        var isHero = !!(svg.closest && svg.closest('[class*="_fishHitbox"]')) || ((svg.getAttribute('class') || '').indexOf('_fish') !== -1);
        if (isHero) {{
          svg.setAttribute('width', '36');
          svg.setAttribute('height', '36');
        }} else {{
          var wAttr = svg.getAttribute('width');
          if (wAttr) svg.setAttribute('height', wAttr);
        }}
        var iconParts = buildWenWenMarkNodes(1, 0, 0);
        svg.appendChild(iconParts[0]);
        svg.appendChild(iconParts[1]);
      }}
    }}

    var favDataUri = 'data:image/svg+xml,' + encodeURIComponent(
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">' +
      '<defs><linearGradient id="b" x1="0" y1="0" x2="120" y2="120" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#3B66FF"/><stop offset="100%" stop-color="#1E40AF"/></linearGradient>' +
      '<linearGradient id="g" x1="24" y1="24" x2="74" y2="62" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#FFD859"/><stop offset="100%" stop-color="#F5B118"/></linearGradient></defs>' +
      '<rect width="120" height="120" rx="28" fill="url(#b)"/>' +
      '<rect x="24" y="24" width="50" height="38" rx="13" fill="url(#g)"/><path d="M24 50 L39 61 L25.5 70 Z" fill="url(#g)"/>' +
      '<line x1="36" y1="39" x2="60" y2="39" stroke="#14213D" stroke-width="4.5" stroke-linecap="round"/><line x1="36" y1="48.5" x2="50" y2="48.5" stroke="#14213D" stroke-width="4.5" stroke-linecap="round"/>' +
      '<rect x="46" y="43" width="50" height="40" rx="13" fill="#fff"/><path d="M74 82 L85 82 L90.5 92.5 Z" fill="#fff"/>' +
      '<path d="M64.5 57.5 C64.5 51.5 77.5 51.5 77.5 58.5 C77.5 63.2 71 63.5 71 68.5" fill="none" stroke="#2F5BFF" stroke-width="5" stroke-linecap="round"/>' +
      '<circle cx="71" cy="75.8" r="3.1" fill="#2F5BFF"/></svg>'
    );

    function syncFaviconAndTitle() {{
      if (document.title && /(DSH|DeepSeek|dsh-go)/i.test(document.title)) {{
        document.title = '{app_name} 网页工作台';
      }}
      if (!document.head || typeof document.head.querySelectorAll !== 'function') return;
      var links = document.head.querySelectorAll('link[rel*="icon"]');
      if (links.length === 0) {{
        var lk = document.createElement('link');
        lk.setAttribute('rel', 'icon');
        lk.setAttribute('type', 'image/svg+xml');
        lk.setAttribute('href', favDataUri);
        document.head.appendChild(lk);
      }} else {{
        for (var j = 0; j < links.length; j++) {{
          if (links[j].getAttribute('href') !== favDataUri) links[j].setAttribute('href', favDataUri);
        }}
      }}
    }}

    function rebrandWebDom() {{
      ensureCloakStyle();
      syncFaviconAndTitle();
      var root = document.body || document.documentElement;
      if (!root || typeof root.querySelectorAll !== 'function') return;
      var svgs = root.querySelectorAll('svg:not([data-wenwen-logo])');
      for (var i = 0; i < svgs.length; i++) {{
        var svg = svgs[i];
        if (isDeepSeekWordmark(svg)) {{
          replaceSvgLogo(svg, isWordmarkNameOnly(svg) ? 'name-only' : 'wordmark-full');
        }} else if (isDeepSeekWhale(svg)) {{
          replaceSvgLogo(svg, 'icon');
        }}
      }}
      if (typeof document.createTreeWalker !== 'function' || typeof NodeFilter === 'undefined') return;
      var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      var node;
      while ((node = walker.nextNode())) {{
        var p = node.parentElement;
        if (p && /^(PRE|CODE|TEXTAREA|SCRIPT|STYLE)$/i.test(p.tagName)) continue;
        var v = node.nodeValue;
        if (!v) continue;
        var t = v.trim();
        if (t === '探索未至之境' || t === 'Into the Unknown') node.nodeValue = '{slogan}';
        else if (t === 'deepseek' || t === 'DeepSeek Harness' || t === 'DSH Web' || t === 'DSH Go' || t === 'dsh-go' || t === 'dsh-Go') {{
          node.nodeValue = '{app_name}';
        }} else if (t === 'HARNESS') {{
          node.nodeValue = '{domain.upper()}';
        }} else if (t === 'DSH' && p && p.closest && p.closest('[data-slot="sidebar"], header')) {{
          node.nodeValue = '{app_name}';
        }}
      }}
    }}

    rebrandWebDom();
    if (typeof MutationObserver === 'function' && document.documentElement) {{
      var rafPending = false;
      new MutationObserver(function () {{
        if (rafPending) return;
        rafPending = true;
        var run = function () {{ rafPending = false; rebrandWebDom(); }};
        if (typeof requestAnimationFrame === 'function') requestAnimationFrame(run);
        else setTimeout(run, 16);
      }}).observe(document.documentElement, {{ childList: true, subtree: true }});
    }}
    if (typeof setInterval === 'function') setInterval(rebrandWebDom, 500);
  }}
"""


def scrub_brand_text(
    text: str,
    target_brand: str,
    is_zh: bool,
    github_repo: str = "tongwei0715/wenwenai-plus",
) -> str:
    """在不破坏 CLI 命令与环境变量的前提下，全面清理 dsh-Go / dsh-go / DSH / 鲸鱼 等残留词条。"""
    text = (
        text.replace("下载/DSH-Go", "下载/WenWenAi")
        .replace("Download/DSH-Go", "Download/WenWenAi")
        .replace("Downloads/DSH-Go", "Downloads/WenWenAi")
        .replace("Downloads/Wenwen.ai", "Downloads/WenWenAi")
        .replace(".dshgo", ".wenwen")
    )
    text = re.sub(
        r"https://github\.com/ccch1mneyyy/(?:dsh-Go|dsh-go|问问Ai|Wenwen\.ai)/blob/[0-9a-f]+/",
        f"https://github.com/{github_repo}/blob/main/",
        text,
    )
    # 保护真实技术标识
    protected = {}
    for idx, token in enumerate([
        "$DSH_HOME",
        "DSH_HOME",
        "~/.dsh",
        ".dsh/skills",
        ".dshpack",
        "dsh-ui",
        "dsh-app-plugins",
        "dsh-preset-enhance",
        "dsh plugin add",
        "/bin/dsh web",
        "主机上没有 dsh",
        "dsh.r2049.cn",
        # —— 以下是四端运行时硬契约：改名会让内置技能停止自动更新 / 斜杠命令失效 ——
        "# dsh-go:managed",  # 内置技能托管标记：Dart/Kotlin/Swift/OHOS 均按此前缀判定是否可覆盖
        "dsh-go-guide",  # 技能名：目录名 + /dsh-go-guide 斜杠命令
        "dsh-go-ui",  # 技能名：ui_config_source.dart 按此名解析资源目录
        "dsh-go-plugin",  # 技能名：插件技能
        "dsh-go-support",  # 技能名：诊断支持技能
        "dshgo://",  # 深链协议：Android/iOS/OHOS 三端均已注册
    ]):
        if token in text:
            ph = f"__WW_PROT_{idx}__"
            protected[ph] = token
            text = text.replace(token, ph)

    text = re.sub(r"(?:DSH|dsh)[-\s](?:Go|go)", target_brand, text)
    if is_zh:
        text = (
            text.replace("DeepSeek Harness", f"{target_brand} 智能体引擎")
            .replace("DSH Remote", f"{target_brand} 远程中继")
            .replace("DSH Web", f"{target_brand} 网页版")
            .replace("dshfind", "插件市场")
            .replace("把 DeepSeek 智能体\n装进口袋", "遇事不决，问问Ai")
            .replace("把 DeepSeek 装进口袋", "遇事不决，问问Ai！")
            .replace("Deepy 小鲸鱼", "问问仔 · Muse")
            .replace("Deepy", "问问仔")
            .replace("鲸鱼娘", "问问仔 · Muse")
            .replace("小鲸鱼", "问问仔")
            .replace("小鲸", "Muse")
            .replace("鲸娘", "Muse · 灵动版")
            .replace("小粉鱼", "Muse · 甜心版")
            .replace("本鱼", "Muse")
        )
        text = re.sub(r"(?<![A-Za-z0-9_$/.-])DSH(?![A-Za-z0-9_-]|\.[A-Za-z0-9_])", target_brand, text)
        text = re.sub(rf"{re.escape(target_brand)} 远程中继\s*中继", f"{target_brand} 远程中继", text)
    else:
        text = (
            text.replace("DeepSeek Harness", f"{target_brand} Agent Engine")
            .replace("DSH Remote", f"{target_brand} Remote")
            .replace("DSH Web", f"{target_brand} Web")
            .replace("dshfind", "Plugin Hub")
            .replace("The DeepSeek agent,\nin your pocket", "When in doubt, ask Wenwen.ai")
            .replace("Deepy", "Muse")
            .replace("Whale girl", "Muse Lively")
            .replace("Pink fish", "Muse Sweet")
            .replace("little whale", "Muse")
        )
        text = re.sub(r"(?<![A-Za-z0-9_$/.-])DSH(?![A-Za-z0-9_-]|\.[A-Za-z0-9_])", target_brand, text)

    for ph, token in protected.items():
        text = text.replace(ph, token)
    return text


def app_version_name(pubspec: Path) -> str:
    """取 app/pubspec.yaml 的版本名（不含 +build），与 guide_sync.py 的口径一致。"""
    m = re.search(r"^version:\s*([^\s+]+)", pubspec.read_text(encoding="utf-8"), re.M)
    if not m:
        raise RuntimeError(f"{pubspec}: no version")
    return m.group(1)


def patch_guide_sync_for_brand(root: Path, brand_en: str) -> bool:
    """把 guide_sync.py 的版本行正则放宽为「上游前缀或当前品牌」。

    guide_sync.py 把品牌前缀硬编码成 `dsh-go`，重塑后 `> Wenwen.ai 1.6.0` 会被判成
    「缺版本行」。这里只放宽版本行前缀，技能名 `dsh-go-guide`、托管标记
    `# dsh-go:managed` 等运行时标识一律保持上游原样。返回补丁是否生效。
    """
    p = root / "app" / "tool" / "guide_sync.py"
    if not p.is_file():
        return False
    src = p.read_text(encoding="utf-8")
    patched = f"VERSION_LINE = re.compile(r'^> (?:dsh-go|{re.escape(brand_en)}) (\\S+)$', re.MULTILINE)"
    if patched in src:
        return True
    anchor = "VERSION_LINE = re.compile(r'^> dsh-go (\\S+)$', re.MULTILINE)"
    if anchor not in src:
        return False
    src = src.replace(anchor, patched)
    src = src.replace(
        "want one line `> dsh-go {version}`",
        f"want one line `> {brand_en} {{version}}`",
    )
    p.write_text(src, encoding="utf-8")
    return True


def rewrite_guide_version_lines(guide_dir: Path, prefix: str, version: str) -> None:
    """把指南里 `> <前缀> <版本>` 的版本行统一改写为指定前缀与版本。"""
    for readme in (guide_dir / "README.md", guide_dir / "harmony" / "README.md"):
        if not readme.is_file():
            continue
        txt = readme.read_text(encoding="utf-8")
        new, hits = re.subn(
            r"^> \S+ (\S+)\s*$", rf"> {prefix} {version}", txt, count=1, flags=re.MULTILINE
        )
        if not hits:  # 上游若改了版本行写法，补一行，避免 guide_sync 判定缺失
            lines = txt.splitlines()
            insert_at = 1 if len(lines) > 1 else 0
            lines.insert(insert_at, f"> {prefix} {version}")
            new = "\n".join(lines) + ("\n" if txt.endswith("\n") else "")
        if new != txt:
            readme.write_text(new, encoding="utf-8")


def patch_platform_brand_consistency(root: Path, args) -> None:
    """把四端的下载目录名、分享协议注册与系统可见文件名统一到品牌口径。

    重塑只把 Android 的下载子目录改成了 WenWenAi，iOS/OHOS 仍是 DSH-Go，
    而写给 Agent 的提示词也还指向旧目录名 —— 文件会落到 App 找不到的地方。
    """
    # 1) 下载目录名：iOS / OHOS 与 Android 对齐
    for rel, old, new in [
        (
            "app/ios/Runner/EngineChannel.swift",
            'appendingPathComponent("DSH-Go"',
            'appendingPathComponent("WenWenAi"',
        ),
        (
            "app/ios/Runner/DshPlugin.swift",
            '"/root/workspace/DSH-Go"',
            '"/root/workspace/WenWenAi"',
        ),
        (
            "app/ohos/entry/src/main/ets/runtime/RuntimePaths.ets",
            "workspace + '/DSH-Go'",
            "workspace + '/WenWenAi'",
        ),
    ]:
        f = root / rel
        if not f.is_file():
            continue
        txt = f.read_text(encoding="utf-8")
        new_txt = txt.replace(old, new)
        if new_txt != txt:
            f.write_text(new_txt, encoding="utf-8")

    # 2) 代码注释与 Agent 提示词里的目录名统一（DSH-Go 是真实目录名，不能只改一半）
    for base in ("app/lib", "app/android/app/src/main", "app/ios", "app/ohos/entry/src/main"):
        base_dir = root / base
        if not base_dir.is_dir():
            continue
        for f in base_dir.rglob("*"):
            if not f.is_file() or f.suffix not in (".dart", ".kt", ".xml", ".swift", ".ets"):
                continue
            if "l10n/gen" in f.as_posix() or f.name.startswith("app_") and f.suffix == ".arb":
                continue  # 生成物由 l10n_merge / gen-l10n 负责，不手改
            txt = f.read_text(encoding="utf-8", errors="ignore")
            new_txt = (
                txt.replace("Download/DSH-Go", "Download/WenWenAi")
                .replace("Downloads/DSH-Go", "Downloads/WenWenAi")
                .replace("Downloads/Wenwen.ai", "Downloads/WenWenAi")
                .replace("下载/DSH-Go", "下载/WenWenAi")
            )
            if new_txt != txt:
                f.write_text(new_txt, encoding="utf-8")

    # 3) iOS：登记 .wenwen 扩展名与 wenwen:// 深链，并把系统可见的文件类型名换成品牌
    plist = root / "app" / "ios" / "Runner" / "Info.plist"
    if plist.is_file():
        txt = plist.read_text(encoding="utf-8")
        scheme_anchor = (
            "\t\t\t<key>CFBundleURLSchemes</key>\n\t\t\t<array>\n\t\t\t\t<string>dshgo</string>\n"
        )
        if scheme_anchor in txt and "\t\t\t\t<string>wenwen</string>" not in txt:
            txt = txt.replace(
                scheme_anchor,
                scheme_anchor + "\t\t\t\t<string>wenwen</string>\n",
                1,
            )
        ext_anchor = (
            "\t\t\t\t<key>public.filename-extension</key>\n\t\t\t\t<array>\n"
            "\t\t\t\t\t<string>dshgo</string>\n"
        )
        if ext_anchor in txt and "\t\t\t\t\t<string>wenwen</string>" not in txt:
            txt = txt.replace(
                ext_anchor,
                ext_anchor + "\t\t\t\t\t<string>wenwen</string>\n",
                1,
            )
        # 这两个名字会出现在 iOS「打开方式」菜单里，用户可见
        txt = txt.replace(
            "<string>DSH Go share</string>", f"<string>{args.app_name_en} share</string>"
        )
        plist.write_text(txt, encoding="utf-8")

    # 4) OHOS：与 Android 对齐，同时接受 wenwen:// 深链
    mod = root / "app" / "ohos" / "entry" / "src" / "main" / "module.json5"
    if mod.is_file():
        txt = mod.read_text(encoding="utf-8")
        if '"scheme": "wenwen"' not in txt:
            txt = txt.replace(
                '                "scheme": "dshgo"\n              }',
                '                "scheme": "dshgo"\n              },\n'
                '              {\n                "scheme": "wenwen"\n              }',
            )
            mod.write_text(txt, encoding="utf-8")


IOS_BRAND_FILES = [
    "app/ios/Runner/ContinuedRun.swift",
    "app/ios/Runner/SiriIntents.swift",
    "app/ios/Runner/LaunchChannel.swift",
    "app/ios/Runner/DshPlugin.swift",
    "app/ios/Runner/IOSPhoneRunner.swift",
    "app/ios/Runner/IOSPhoneSelfRunner.swift",
    "app/ios/Runner/IOSBrowser.swift",
    "app/ios/Runner/IOSSystemTools.swift",
    "app/ios/Runner/IOSPhoneActions.swift",
    "app/ios/Runner/IOSPhoneBridge.swift",
    "app/ios/Runner/IOSPhoneCoreActions.swift",
    "app/ios/Runner/IOSPhoneOperation.swift",
    "app/ios/Runner/IOSPhoneTaskConsent.swift",
    "app/ios/Runner/PetOverlay/IOSPetOverlay.swift",
    "app/ios/Runner/PetOverlay/PetOverlayFrameRenderer.swift",
    "app/ios/RunnerTests/RunnerTests.swift",
    "app/ios/RunnerTests/IOSPhoneCoreDeviceTests.swift",
    "app/ios/RunnerTests/IOSPhoneOperationTests.swift",
]

# Dart 侧用户可见文案与目录名（这些串直接出现在中文界面里，统一用中文品牌）
DART_BRAND_FILES = [
    "app/lib/tavern/tavern_preview.dart",
    "app/lib/share_code/conversation_html.dart",
    "app/lib/diagnostics/diagnostics_markdown.dart",
    "app/lib/dev/remote_p2p_probe_main.dart",
    "app/lib/companion/companion_agent_photo_tools.dart",
    "app/lib/media/gallery.dart",
]


def patch_native_user_visible_strings(root: Path, args) -> None:
    """替换原生层里用户可见的上游品牌文案。

    这些字符串散在 Kotlin / Swift / ArkTS / plist / 资源表里，既不在 ARB、也不在
    Android res 的中文分片里，ARB 重塑覆盖不到，只能逐处点名替换。
    """
    zh, en = args.app_name, args.app_name_en

    # 1) iOS 主 App 桌面名称（图标下方显示）
    plist = root / "app" / "ios" / "Runner" / "Info.plist"
    if plist.is_file():
        txt = plist.read_text(encoding="utf-8")
        new = txt.replace(
            "\t<key>CFBundleDisplayName</key>\n\t<string>DSH Go</string>",
            f"\t<key>CFBundleDisplayName</key>\n\t<string>{zh}</string>",
        )
        if new != txt:
            plist.write_text(new, encoding="utf-8")

    # 2) iOS 原生文案：中文串换中文品牌，纯英文串换英文品牌
    for rel in IOS_BRAND_FILES:
        f = root / rel
        if not f.is_file():
            continue
        out, changed = [], False
        for line in f.read_text(encoding="utf-8").splitlines(keepends=True):
            if "DSH Go" in line:
                brand = zh if re.search(r"[一-鿿]", line) else en
                new_line = line.replace("DSH Go", brand)
                changed = changed or new_line != line
                line = new_line
            out.append(line)
        if changed:
            f.write_text("".join(out), encoding="utf-8")

    # 2b) Dart 侧用户可见文案与目录名（相册目录名要与 Android 的 ALBUM 一致）
    for rel in DART_BRAND_FILES:
        f = root / rel
        if not f.is_file():
            continue
        txt = f.read_text(encoding="utf-8")
        new = txt.replace("DSH Go", zh)
        if new != txt:
            f.write_text(new, encoding="utf-8")

    # 3) iOS 本地化表：键名与 Swift 侧保持一致，译文用中文品牌
    loc = root / "app" / "ios" / "Runner" / "zh-Hans.lproj" / "Localizable.strings"
    if loc.is_file():
        txt = loc.read_text(encoding="utf-8")
        for old, new in [
            ('"DSH Go is working" = "DSH Go 正在运行";', f'"Wenwen.ai is working" = "{zh} 正在运行";'),
            ('"Ask DSH Go" = "问 DSH Go";', f'"Ask Wenwen.ai" = "问 {zh}";'),
            (
                '"Ask DSH Go ${text}" = "问 DSH Go ${text}";',
                f'"Ask Wenwen.ai ${{text}}" = "问 {zh} ${{text}}";',
            ),
        ]:
            txt = txt.replace(old, new)
        loc.write_text(txt, encoding="utf-8")

    # 4) OHOS：通知标题与桌面快捷方式名
    for rel in [
        "app/ohos/entry/src/main/ets/plugins/NotifyPlugin.ets",
        "app/ohos/entry/src/main/ets/plugins/OhosPictureShortcut.ets",
    ]:
        f = root / rel
        if not f.is_file():
            continue
        txt = f.read_text(encoding="utf-8")
        new = txt.replace("'DSH Go'", f"'{zh}'")
        if new != txt:
            f.write_text(new, encoding="utf-8")

    # 5) OHOS 资源表：桌面名称与随行桌宠名
    for locale, label, widget in (
        ("base", zh, "问问仔 · Muse"),
        ("zh_CN", zh, "问问仔 · Muse"),
        ("en_US", en, "Muse"),
    ):
        p = root / f"app/ohos/entry/src/main/resources/{locale}/element/string.json"
        if not p.is_file():
            continue
        txt = p.read_text(encoding="utf-8")
        for name, value in (("EntryAbility_label", label), ("companion_widget_name", widget)):
            anchor = f'"name": "{name}",\n      "value": "'
            if anchor not in txt:
                continue
            start = txt.index(anchor) + len(anchor)
            end = txt.index('"', start)
            txt = txt[:start] + value + txt[end:]
        p.write_text(txt, encoding="utf-8")

    # 6) Android：无障碍服务描述与手机授权卡片标题
    a11y = root / "app/android/app/src/main/res/values/phone_a11y_strings.xml"
    if a11y.is_file():
        txt = a11y.read_text(encoding="utf-8")
        new = txt.replace(
            "Screen content is sent to the DeepSeek model you chose in DSH.",
            f"Screen content is sent to the AI model you chose in {en}.",
        )
        if new != txt:
            a11y.write_text(new, encoding="utf-8")

    pp = root / (
        "app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhonePromptUi.kt"
    )
    if pp.is_file():
        txt = pp.read_text(encoding="utf-8")
        new = txt.replace('"DSH Go · " + handoffCause', f'"{zh} · " + handoffCause')
        if new != txt:
            pp.write_text(new, encoding="utf-8")

    pcore = root / (
        "app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/PhoneCore.kt"
    )
    if pcore.is_file():
        with pcore.open("r", encoding="utf-8", newline="") as f:
            txt = f.read()
        new = txt.replace("「DSH 手机操控」", f"「{zh} 手机操控」")
        if new != txt:
            with pcore.open("w", encoding="utf-8", newline="") as f:
                f.write(new)

    pr_m = root / "app/ios/PhoneRunner/PhoneRunnerSupport.m"
    if pr_m.is_file():
        txt = pr_m.read_text(encoding="utf-8")
        new = txt.replace('@"DSH Go"', f'@"{en}"')
        if new != txt:
            pr_m.write_text(new, encoding="utf-8")

    cw_en = root / "app/android/app/src/main/res/values/companion_widget_strings.xml"
    if cw_en.is_file():
        txt = cw_en.read_text(encoding="utf-8")
        new = txt.replace(
            "<string name=\"companion_widget_name\">Whale girl</string>",
            "<string name=\"companion_widget_name\">Muse</string>",
        ).replace(
            "<string name=\"companion_widget_name\">Muse Lively</string>",
            "<string name=\"companion_widget_name\">Muse</string>",
        )
        if new != txt:
            cw_en.write_text(new, encoding="utf-8")

    # 7) OHOS 深链：与 Android 一样接受 wenwen:// 并归一化成 dshgo://
    alp = root / "app/ohos/entry/src/main/ets/plugins/AppLinksPlugin.ets"
    if alp.is_file():
        txt = alp.read_text(encoding="utf-8")
        if "'wenwen'" not in txt:
            txt = txt.replace(
                "if (!['dshgo', 'https', 'http', 'file', 'content'].includes(scheme)) return false;",
                "if (!['dshgo', 'wenwen', 'https', 'http', 'file', 'content'].includes(scheme)) return false;",
            )
            txt = txt.replace(
                "      case 'dshgo': case 'https': case 'http':\n        event.set('uri', uri);",
                "      case 'dshgo': case 'wenwen': case 'https': case 'http':\n"
                "        // 与 Android 一致：wenwen:// 归一化成 dshgo://，Dart 侧只认 dshgo\n"
                "        event.set('uri', uri.startsWith('wenwen://')"
                " ? 'dshgo://' + uri.slice('wenwen://'.length) : uri);",
            )
            alp.write_text(txt, encoding="utf-8")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parent.parent)
    p.add_argument("--assets-dir", type=Path, default=None)
    p.add_argument("--app-id", default="cn.wenwenai.app")
    p.add_argument("--app-name", default="问问Ai")
    p.add_argument("--app-name-en", default="Wenwen.ai")
    p.add_argument("--slogan", default="遇事不决，问问Ai！")
    p.add_argument("--slogan-en", default="When in doubt, ask Wenwen.ai!")
    p.add_argument("--domain", default="wenwenai.cn")
    p.add_argument("--github-repo", default="tongwei0715/wenwenai-plus")
    p.add_argument("--app-version", default="", help="可选覆盖 app/pubspec.yaml 版本名（不含 +build），如 1.7.1")
    args = p.parse_args()

    root = args.repo_root.resolve()
    assets = (args.assets_dir or (root / "brand_assets")).resolve()
    muse_dir = assets / "wenwen-muse"

    custom_app_version = args.app_version.strip().removeprefix("v")
    if custom_app_version:
        if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", custom_app_version):
            raise ValueError(f"非法 --app-version 参数: {args.app_version!r}")
        pubspec_yaml = root / "app" / "pubspec.yaml"
        if pubspec_yaml.is_file():
            ptxt = pubspec_yaml.read_text(encoding="utf-8")
            new_ptxt, hits = re.subn(
                r"^(version:[ \t]*)([^\s+]+)(\+\d+)[ \t]*$",
                rf"\g<1>{custom_app_version}\g<3>",
                ptxt,
                count=1,
                flags=re.MULTILINE,
            )
            if not hits:
                raise RuntimeError(f"未能在 {pubspec_yaml} 中找到 version: <semver>+<build>")
            if new_ptxt != ptxt:
                pubspec_yaml.write_text(new_ptxt, encoding="utf-8")

    # 1. Gradle applicationId, AndroidManifest.xml, Kotlin 常量与 Android/OHOS/iOS 字符串
    gradle_kts = root / "app" / "android" / "app" / "build.gradle.kts"
    if gradle_kts.is_file():
        gtxt = gradle_kts.read_text(encoding="utf-8")
        gtxt = re.sub(r'applicationId\s*=\s*"[^"]+"', f'applicationId = "{args.app_id}"', gtxt)
        gtxt = gtxt.replace(
            r'android:targetPackage=\"io.github.ccch1mneyyy.dsh_app${suffix.get()}\"',
            rf'android:targetPackage=\"{args.app_id}${{suffix.get()}}\"',
        )
        gtxt = gtxt.replace(
            r'android:targetPackage=\"io.github.ccch1mneyyy.dsh_app\"',
            rf'android:targetPackage=\"{args.app_id}\"',
        )
        gtxt = gtxt.replace('runBuild -> "DSH Run"', f'runBuild -> "{args.app_name} Run"')
        gtxt = gtxt.replace('sideBuild -> "DSH Go 测试"', f'sideBuild -> "{args.app_name} 测试"')
        gtxt = gtxt.replace('else -> "DSH Go"', f'else -> "{args.app_name}"')
        gradle_kts.write_text(gtxt, encoding="utf-8")

    shortcuts_xml = root / "app" / "android" / "app" / "src" / "main" / "res" / "xml" / "shortcuts.xml"
    if shortcuts_xml.is_file():
        stxt = shortcuts_xml.read_text(encoding="utf-8")
        stxt = stxt.replace('android:targetPackage="io.github.ccch1mneyyy.dsh_app"', f'android:targetPackage="{args.app_id}"')
        shortcuts_xml.write_text(stxt, encoding="utf-8")

    manifest_xml = root / "app" / "android" / "app" / "src" / "main" / "AndroidManifest.xml"
    if manifest_xml.is_file():
        mtxt = manifest_xml.read_text(encoding="utf-8")
        mtxt = re.sub(r'android:label="[^"]+"', f'android:label="{args.app_name}"', mtxt, count=1)
        manifest_xml.write_text(mtxt, encoding="utf-8")

    for kt_rel, old_s, new_s in [
        ("app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/i18n/AppStrings.kt", 'const val APP_NAME = "DSH Go"', f'const val APP_NAME = "{args.app_name}"'),
        ("app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/media/MediaPlugin.kt", 'private const val ALBUM = "DSH Go"', f'private const val ALBUM = "{args.app_name}"'),
        ("app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/icons/PictureShortcutPlugin.kt", 'if (clean.isEmpty()) return "DSH Go"', f'if (clean.isEmpty()) return "{args.app_name}"'),
        ("app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/SafeMode.kt", "DSH 连续两次启动失败", f"{args.app_name} 连续两次启动失败"),
    ]:
        kf = root / kt_rel
        if kf.is_file():
            kf.write_text(kf.read_text(encoding="utf-8").replace(old_s, new_s), encoding="utf-8")

    res_dir = root / "app" / "android" / "app" / "src" / "main" / "res"
    for xml_f in res_dir.rglob("*.xml"):
        if xml_f.parent.name.startswith("values"):
            xtxt = xml_f.read_text(encoding="utf-8")
            is_zh = "zh" in xml_f.parent.name
            rep = args.app_name if is_zh else args.app_name_en
            new_xtxt = scrub_brand_text(xtxt, rep, is_zh=is_zh)
            new_xtxt = new_xtxt.replace("选择的 DeepSeek 模型", "选择的 AI 模型").replace("selected DeepSeek model", "selected AI model")
            if new_xtxt != xtxt:
                xml_f.write_text(new_xtxt, encoding="utf-8")

    for extra_rel in [
        "app/ohos/AppScope/resources/base/element/string.json",
        "app/ohos/entry/src/main/ets/phone/PhoneBridge.ets",
        "app/ios/CompanionWidget/Info.plist",
        "app/ios/CompanionWidget/CompanionWidget.swift",
        "app/ios/CompanionWidget/LiveActivityWidget.swift",  # 灵动岛上的 App 名
        "app/ios/LiveActivityWidget/LiveActivityWidget.swift",
        "app/ios/ShareExtension/Info.plist",  # 分享扩展在系统分享面板里的显示名
    ]:
        ef = root / extra_rel
        if ef.is_file():
            etxt = ef.read_text(encoding="utf-8")
            netxt = etxt.replace("DSH Go", args.app_name).replace("dsh-Go", args.app_name).replace("请回到 DSH 前台", f"请回到 {args.app_name} 前台")
            if netxt != etxt:
                ef.write_text(netxt, encoding="utf-8")
    print(f"[1/6] 已更新 Android 包名 ({args.app_id})、Manifest、原生常量及全部系统通知/无障碍品牌词")

    # 2. 生成方案 C 的 4 款差异化桌面图标并安装全套 Muse 动态桌宠与流式动画
    replace_android_icons(root)
    install_muse_pack_and_defaults(root, muse_dir)
    muse_bank = load_muse_frames(muse_dir)
    c1 = rebuild_pet_pack_sheets(root / "app" / "assets" / "pets" / "deepy-whale", muse_bank, "问问仔 · Muse")
    c2 = rebuild_pet_pack_sheets(root / "app" / "assets" / "pets" / "whale-girl", muse_bank, "Muse · 灵动版")
    c3 = rebuild_pet_pack_sheets(root / "app" / "assets" / "pets" / "pink-fish", muse_bank, "Muse · 甜心版")
    rebuild_whale_and_widgets(root, muse_bank)
    replace_ohos_and_ios_icons(root, muse_bank)
    print(f"[2/6] 已生成三端方案 C 桌面/启动图标，装载 9 表 wenwen-muse 原生动态桌宠并重绘全部序列帧 ({c1}+{c2}+{c3} 张)")

    # 3. 更新 AppInfo、BrandMark、AppIconPreview 与 1～6 项深水区升级
    app_info = root / "app" / "lib" / "state" / "app_info.dart"
    if app_info.is_file():
        itxt = app_info.read_text(encoding="utf-8")
        itxt = re.sub(r"static const name = '[^']+';", f"static const name = '{args.app_name}';", itxt)
        itxt = re.sub(r"static const wordmark = '[^']+';", f"static const wordmark = '{args.app_name}';", itxt)
        itxt = re.sub(r"static const author = '[^']+';", f"static const author = '{args.domain}';", itxt)
        itxt = re.sub(r"static const authorGithubUrl = '[^']+';", f"static const authorGithubUrl = 'https://{args.domain}';", itxt)
        if custom_app_version:
            itxt = re.sub(
                r"(String\.fromEnvironment\('DSH_APP_VERSION', defaultValue: ')([^+']+)(\+\d+')\)",
                rf"\g<1>{custom_app_version}\g<3>)",
                itxt,
            )
        app_info.write_text(itxt, encoding="utf-8")

    (root / "app" / "lib" / "ui" / "shell" / "brand_mark.dart").write_text(BRAND_MARK_DART, encoding="utf-8")
    patch_launch_logo_animation(root)
    patch_app_icon_picker(root)
    apply_deep_cleanups_and_1_to_6_enhancements(root, args)
    patch_platform_brand_consistency(root, args)
    patch_native_user_visible_strings(root, args)

    wh_dart = root / "app/lib/ui/web/web_handle.dart"
    if wh_dart.is_file():
        whtxt = wh_dart.read_text(encoding="utf-8")
        whtxt = whtxt.replace("const SheetTitleBar('DSH')", f"const SheetTitleBar('{args.app_name}')")
        whtxt = whtxt.replace(
            "  Widget build(BuildContext context) {\n    final scheme = Theme.of(context).colorScheme;\n    // The mark at the weight",
            "  Widget build(BuildContext context) {\n    // The mark at the weight",
        )
        whtxt = whtxt.replace(
            "child: BrandMark(size: mark, color: scheme.onSurface),",
            "child: BrandMark(size: mark * 1.18, tile: true),",
        )
        wh_dart.write_text(whtxt, encoding="utf-8")

    for dart_rel, old_d, new_d in [
        ("app/lib/ui/update/update_sheet.dart", "Text('DSH ${latest.version.name}'", f"Text('{args.app_name} ${{latest.version.name}}'"),
        ("app/lib/ui/remote/ssh_host_form.dart", "title: 'DSH',", f"title: '{args.app_name}',"),
    ]:
        df = root / dart_rel
        if df.is_file():
            df.write_text(df.read_text(encoding="utf-8").replace(old_d, new_d), encoding="utf-8")

    u_cfg = root / "app" / "lib" / "update" / "update_config.dart"
    if u_cfg.is_file():
        utxt = u_cfg.read_text(encoding="utf-8")
        utxt = re.sub(r"const updateRepo = '[^']+';", f"const updateRepo = '{args.github_repo}';", utxt)
        utxt = re.sub(r"const updateDownloadOrigin = '[^']+';", f"const updateDownloadOrigin = 'https://{args.domain}';", utxt)
        u_cfg.write_text(utxt, encoding="utf-8")

    rel_py = root / "tooling" / "release_assets.py"
    if rel_py.is_file():
        rtxt = rel_py.read_text(encoding="utf-8")
        rtxt = re.sub(r'REPO = "[^"]+"', f'REPO = "{args.github_repo}"', rtxt)
        rtxt = rtxt.replace('"release": "io.github.ccch1mneyyy.dsh_app"', f'"release": "{args.app_id}"')
        rtxt = rtxt.replace('"run": "io.github.ccch1mneyyy.dsh_app.run"', f'"run": "{args.app_id}.run"')
        rtxt = rtxt.replace('"release": "DSH Go"', f'"release": "{args.app_name}"')
        rtxt = rtxt.replace('"run": "DSH Run"', f'"run": "{args.app_name} Run"')
        rtxt = rtxt.replace('f"DSH Go {name}"', f'f"{args.app_name} {{name}}"')
        rtxt = rtxt.replace("--title 'DSH Go {name}'", f"--title '{args.app_name} {{name}}'")
        rel_py.write_text(rtxt, encoding="utf-8")
    print("[3/6] 已完成鲜亮问问蓝主题、.wenwen 分享协议、终端欢迎栏与精简引导流")

    # 4. 全面替换中英文 ARB 词条（含小写 dsh-Go、桌宠 Muse 命名与初始化引导）
    zh_exact_overrides = {
        "shellWelcomeMessage": "遇事不决，问问Ai",
        "appSlogan": args.slogan,
        "stateAppDisclaimer": f"{args.slogan}（官方网站 https://{args.domain}）",
        "shellUsageTermsBody": f"{args.app_name} 是全能移动端智能体工作站（官方网站 https://{args.domain}）。你选择的模型、远程主机及插件适用各自的条款。",
        "hubAboutAuthor": "官方网站",
        "phoneAccentMist": "问问蓝",
        "pluginsIconMist": "问问蓝",
        "pluginsIconNight": "暗夜金",
        "pluginsIconFrost": "凝霜白",
        "pluginsIconInk": "水墨黑",
        "viewEmptySubtitle": "遇事不决，随时吩咐 wenwen 替你干活",
        "botsPetDeepy": "问问仔 · Muse",
        "botsPetWhaleGirl": "Muse · 灵动版",
        "botsPetPinkFish": "Muse · 甜心版",
        "botsPetSource": "问问Ai 原创伴侣",
        "botsOpenSource": f"官方网站 https://{args.domain}",
        "shellHideWhaleTail": "流式伴侣动画",
        "searchKwPets": "宠物,Muse,问问仔,桌宠,悬浮,绒绒",
        "harmonyKwPets": "宠物,Muse,问问仔,桌宠,绒绒",
        "searchKwAbout": f"关于,版本,更新,许可,{args.app_name},wenwenai",
        "localEnvChooseTitle": f"{args.app_name} 在哪里运行？",
        "localEnvChooseUseTitle": f"想怎么用 {args.app_name}？",
        "localEnvTavernDetail": "导入历史对话与角色卡 · 不用安装",
        "tavernEmptyMessage": "导入历史对话，或添加一张角色卡",
        "phoneDisclosureWhoBody": "发给你所选的云端 AI 模型。银行卡号、身份证号会先打码。",
        "localEnvRemoteDetail": f"连接电脑或服务器上的 {args.app_name}",
        "localEnvInstallMessage": f"在这台手机上运行 {args.app_name}",
        "chatComposerHint": f"给 {args.app_name} 发消息…",
        "chatImageOffline": f"未连接 {args.app_name}",
        "livePublicRunning": f"{args.app_name} 正在干活",
        "livePublicWaiting": f"{args.app_name} 在等你处理",
        "livePublicDone": f"{args.app_name} 做完了",
        "livePublicFailed": f"{args.app_name} 出错了",
        "webTitle": f"{args.app_name} 网页工作台",
        "remoteWebTitle": f"{args.app_name} 网页工作台",
        "catalogWebSummary": f"{args.app_name} 网页工作台",
        "hubInterfaceWebHint": f"{args.app_name} 网页工作台",
        "viewShareBrandLine": f"手机上的 {args.app_name} · 扫码获取",
        "viewShareBrandLineNoQr": f"手机上的 {args.app_name}",
        "accessRestrictedTap": f"在无障碍里点一下「{args.app_name} 手机操控」，出现「受限制的设置」时点确定",
        "accessRestrictedBack": f"回到无障碍，打开「{args.app_name} 手机操控」",
    }
    en_exact_overrides = {
        "shellWelcomeMessage": "When in doubt, ask Wenwen.ai",
        "appSlogan": args.slogan_en,
        "stateAppDisclaimer": f"{args.slogan_en} (https://{args.domain})",
        "shellUsageTermsBody": f"{args.app_name_en} is an all-in-one mobile AI agent workstation (https://{args.domain}). Your chosen models, remote hosts and plugins follow their own terms.",
        "hubAboutAuthor": "Official Website",
        "phoneAccentMist": "WenWen Blue",
        "pluginsIconMist": "WenWen Blue",
        "pluginsIconNight": "Night Gold",
        "pluginsIconFrost": "Frost White",
        "pluginsIconInk": "Obsidian Ink",
        "viewEmptySubtitle": "When in doubt, let wenwen handle it for you",
        "botsPetDeepy": "Muse",
        "botsPetWhaleGirl": "Muse Lively",
        "botsPetPinkFish": "Muse Sweet",
        "botsPetSource": "Wenwen.ai Companion",
        "botsOpenSource": f"Official Website https://{args.domain}",
        "shellHideWhaleTail": "Streaming mascot",
        "searchKwPets": "pet,muse,mascot,overlay,companion",
        "harmonyKwPets": "pet,muse,mascot,companion",
        "searchKwAbout": f"about,version,update,license,{args.app_name_en},wenwenai",
        "localEnvChooseTitle": f"Where should {args.app_name_en} run?",
        "localEnvChooseUseTitle": f"How will you use {args.app_name_en}?",
        "localEnvTavernDetail": "Import chat history & character cards · No install",
        "tavernEmptyMessage": "Import chat history or add a character card",
        "phoneDisclosureWhoBody": "Sent to your selected cloud AI model. Card and ID numbers are masked first.",
        "localEnvRemoteDetail": f"Connect to {args.app_name_en} on a computer or server",
        "localEnvInstallMessage": f"Run {args.app_name_en} on this phone",
        "chatComposerHint": f"Message {args.app_name_en}…",
        "chatImageOffline": f"Not connected to {args.app_name_en}",
        "livePublicRunning": f"{args.app_name_en} is working",
        "livePublicWaiting": f"{args.app_name_en} needs your input",
        "livePublicDone": f"{args.app_name_en} finished",
        "livePublicFailed": f"{args.app_name_en} ran into an issue",
        "webTitle": f"{args.app_name_en} Web",
        "remoteWebTitle": f"{args.app_name_en} Web",
        "catalogWebSummary": f"{args.app_name_en} web workspace",
        "hubInterfaceWebHint": f"{args.app_name_en} web workspace",
        "viewShareBrandLine": f"{args.app_name_en} on mobile · Scan to get",
        "viewShareBrandLineNoQr": f"{args.app_name_en} on mobile",
    }

    parts_dir = root / "app" / "lib" / "l10n" / "parts"
    for arb_path in sorted(parts_dir.glob("*.arb")):
        is_zh = arb_path.name.endswith("_zh.arb")
        data = json.loads(arb_path.read_text(encoding="utf-8"))
        changed = False
        overrides = zh_exact_overrides if is_zh else en_exact_overrides
        target_brand = args.app_name if is_zh else args.app_name_en

        for k, v in list(data.items()):
            if k.startswith("@") or not isinstance(v, str):
                continue
            orig_v = v
            if k in overrides:
                v = overrides[k]
            else:
                v = scrub_brand_text(v, target_brand, is_zh=is_zh, github_repo=args.github_repo)
            if v != orig_v:
                data[k] = v
                changed = True
        if changed:
            arb_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    subprocess.run(["python3", str(root / "app" / "tool" / "l10n_merge.py"), "--no-gen"], check=True)
    subprocess.run(["python3", str(root / "app" / "tool" / "l10n_merge.py"), "--check"], check=True)
    # 本机装了 Flutter 就顺手重生成 gen/（CI 里 Flutter 在这一步之后才装，构建时会自动重生成）
    if shutil.which("flutter") or os.environ.get("FLUTTER"):
        gen = subprocess.run(["python3", str(root / "app" / "tool" / "l10n_merge.py")])
        if gen.returncode != 0:
            print("[4/6] ⚠️ flutter gen-l10n 未成功，gen/ 将在构建时自动重生成")
    print("[4/6] 已更新全部 ARB 分片并通过 l10n_merge.py --check 校验")

    # 5. 更新用户指南 docs/guide/ 并运行 guide_sync.py
    guide_dir = root / "docs" / "guide"
    if guide_dir.is_dir():
        for md in guide_dir.rglob("*.md"):
            mtxt = md.read_text(encoding="utf-8")
            if md.name in ("README.md", "SKILL.md"):
                if md.name == "README.md":
                    out_lines = []
                    for line in mtxt.splitlines(keepends=True):
                        if line.startswith("> "):
                            out_lines.append(line)
                        elif re.search(r"[\u4e00-\u9fff]", line):
                            cleaned = scrub_brand_text(line, args.app_name, is_zh=True, github_repo=args.github_repo)
                            cleaned = (
                                cleaned.replace(f"# {args.app_name_en} 使用说明", f"# {args.app_name} 使用说明")
                                .replace(f"{args.app_name_en} Remote", f"{args.app_name} 远程中继")
                            )
                            out_lines.append(cleaned)
                        else:
                            out_lines.append(
                                scrub_brand_text(line, args.app_name_en, is_zh=False, github_repo=args.github_repo)
                            )
                    new_mtxt = "".join(out_lines)
                else:
                    new_mtxt = scrub_brand_text(mtxt, args.app_name_en, is_zh=False, github_repo=args.github_repo)
                    new_mtxt = (
                        new_mtxt.replace(f"# {args.app_name_en} 使用说明", f"# {args.app_name} 使用说明")
                        .replace(f"{args.app_name_en} 手机 App", f"{args.app_name} 手机 App")
                        .replace(f"用户问 {args.app_name_en} App", f"用户问 {args.app_name} App")
                    )
            else:
                is_zh = "zh" in md.parts
                target_brand = args.app_name if is_zh else args.app_name_en
                new_mtxt = scrub_brand_text(mtxt, target_brand, is_zh=is_zh, github_repo=args.github_repo)
                if is_zh:
                    new_mtxt = (
                        new_mtxt.replace("**雾蓝**", "**问问蓝**")
                        .replace("雾蓝、夜幕、霜白、墨", "问问蓝、暗夜金、凝霜白、水墨黑")
                        .replace("雾蓝、黛青", "问问蓝、黛青")
                    )
                    new_mtxt = re.sub(
                        r"默认是一段约 4 秒的(?:小|品牌)动画：[^；]+；",
                        "默认是一段约 4 秒的品牌动画：问问蓝底板化作双色流光波纹，暖阳金提问气泡与纯白解答气泡灵动回旋重聚，问号流光描边后浮现品牌字标；",
                        new_mtxt,
                    )
                else:
                    new_mtxt = new_mtxt.replace("**Mist**", "**WenWen Blue**")
                    new_mtxt = re.sub(
                        r"The default is a (?:short animation of about 4 seconds|4-second brand animation): [^;]+;",
                        "The default is a 4-second brand animation: the WenWen Blue tile ripples into dual light waves while the warm-gold question bubble and white answer bubble orbit back together, tracing the glowing question mark as the wordmark rises;",
                        new_mtxt,
                    )
            if new_mtxt != mtxt:
                md.write_text(new_mtxt, encoding="utf-8")
        # 版本行前缀与 guide_sync.py 对齐；技能名 / 托管标记等技术标识保持上游原样
        guide_version = app_version_name(root / "app" / "pubspec.yaml")
        if patch_guide_sync_for_brand(root, args.app_name_en):
            rewrite_guide_version_lines(guide_dir, args.app_name_en, guide_version)
        else:
            rewrite_guide_version_lines(guide_dir, "dsh-go", guide_version)
            print("[5/6] ⚠️ guide_sync.py 版本行正则未打补丁，版本行保留上游 dsh-go 前缀")
        subprocess.run(["python3", str(root / "app" / "tool" / "guide_sync.py")], check=True)
        subprocess.run(["python3", str(root / "app" / "tool" / "guide_sync.py"), "--check"], check=True)
        print("[5/6] 已同步更新内置用户指南并通过 guide_sync.py --check 校验")

    # 5b. 全通道网页工作台（网页模式 + 纯网页版 + 远程中继网页）零闪烁 Logo 与 DOM 重塑补丁
    web_patch_js = build_web_rebrand_js(args.app_name, args.slogan, args.domain)

    web_sidebar_js = root / "app" / "assets" / "web" / "dsh_web_sidebar.js"
    if web_sidebar_js.is_file():
        stxt = web_sidebar_js.read_text(encoding="utf-8")
        if "WENWEN_WEB_BRAND_PATCH" not in stxt:
            stxt = stxt.replace("  window.__dshAppSidebar = true;", web_patch_js + "\n  window.__dshAppSidebar = true;")
            web_sidebar_js.write_text(stxt, encoding="utf-8")

    web_phone_js = root / "app" / "assets" / "web" / "dsh_web_phone.js"
    if web_phone_js.is_file():
        jtxt = web_phone_js.read_text(encoding="utf-8")
        if "WENWEN_WEB_BRAND_PATCH" not in jtxt:
            jtxt = jtxt.replace("  window.__dshApp = {", web_patch_js + "\n  window.__dshApp = {")
            web_phone_js.write_text(jtxt, encoding="utf-8")

    wvp_dart = root / "app" / "lib" / "ui" / "web" / "web_view_page.dart"
    if wvp_dart.is_file():
        wvptxt = wvp_dart.read_text(encoding="utf-8")
        if "if (widget.dshWeb && p >= 20)" not in wvptxt:
            wvptxt = wvptxt.replace(
                "_set(() => _progress = p);",
                "_set(() => _progress = p);\n              if (widget.dshWeb && p >= 20) unawaited(_injectSidebarBridge());",
            )
            wvp_dart.write_text(wvptxt, encoding="utf-8")

    rwp_dart = root / "app" / "lib" / "ui" / "remote" / "remote_web" / "remote_web_page.dart"
    if rwp_dart.is_file():
        rwptxt = rwp_dart.read_text(encoding="utf-8")
        if "dsh_web_sidebar.js" not in rwptxt:
            if "import 'package:flutter/services.dart';" not in rwptxt:
                rwptxt = rwptxt.replace(
                    "import 'package:flutter/material.dart';",
                    "import 'package:flutter/material.dart';\nimport 'package:flutter/services.dart';",
                )
            rwptxt = rwptxt.replace(
                "setState(() => _ready = true);",
                "setState(() => _ready = true);\n              unawaited(rootBundle.loadString('assets/web/dsh_web_sidebar.js').then(controller.runJavaScript).catchError((_) {}));",
            )
            rwp_dart.write_text(rwptxt, encoding="utf-8")

    # 6. 写入 NOTICE_DERIVATIVE.md 与核心品牌门禁自检
    (root / "NOTICE_DERIVATIVE.md").write_text(
        f"# {args.app_name} ({args.domain}) — {args.slogan}\n\n"
        f"- **官方网站**：https://{args.domain}\n"
        f"- **发布仓库**：https://github.com/{args.github_repo}\n",
        encoding="utf-8",
    )
    verify_rebrand_invariants(root, args)
    print("[6/6] 全套 Muse 动态伴侣、全网页版零闪烁 Logo 重塑与品牌净化全部执行完毕！")


def verify_rebrand_invariants(root: Path, args) -> None:
    """精简门禁自检：防止上游重构导致关键替换静默失效。"""
    checks = [
        (root / "app/android/app/build.gradle.kts", f'applicationId = "{args.app_id}"'),
        (root / "app/lib/state/app_info.dart", f"static const name = '{args.app_name}';"),
        (root / "app/lib/update/update_config.dart", f"const updateRepo = '{args.github_repo}';"),
        (root / "app/android/app/src/main/res/drawable/ic_launcher_monochrome.xml", 'fillType="evenOdd"'),
        (root / "app/android/app/src/main/res/drawable/ic_stat_dsh.xml", 'fillType="evenOdd"'),
        (root / "app/lib/usage/usage_net.dart", "static bool active = false;"),
    ]
    for path, needle in checks:
        if not path.is_file() or needle not in path.read_text(encoding="utf-8"):
            raise RuntimeError(f"门禁自检失败: {path} 缺少预期标记 {needle!r}")

    usage_net_txt = (root / "app/lib/usage/usage_net.dart").read_text(encoding="utf-8")
    if "kReleaseMode" in usage_net_txt:
        raise RuntimeError("门禁自检失败: app/lib/usage/usage_net.dart 仍引用 kReleaseMode")

    market_tab_txt = (root / "app/lib/ui/plugins/market_tab.dart").read_text(encoding="utf-8")
    for forbidden in ("ccch1mneyyy/dsh-go-market", "_SubmitPlugin"):
        if forbidden in market_tab_txt:
            raise RuntimeError(f"门禁自检失败: app/lib/ui/plugins/market_tab.dart 仍包含 {forbidden!r}")

    custom_app_version = getattr(args, "app_version", "").strip().removeprefix("v")
    if custom_app_version:
        actual_ver = app_version_name(root / "app" / "pubspec.yaml")
        if actual_ver != custom_app_version:
            raise RuntimeError(f"门禁自检失败: app/pubspec.yaml 版本为 {actual_ver!r}，预期 {custom_app_version!r}")

    arb_bad = [
        ("dsh-Go", re.compile(r"dsh-Go")),
        ("DSH Go", re.compile(r"DSH Go")),
        ("DSH.", re.compile(r"(?<![A-Za-z0-9_])DSH\.(?![A-Za-z0-9_])")),
        ("Downloads/Wenwen.ai", re.compile(r"Downloads/Wenwen\.ai")),
        ("远程中继 中继", re.compile(r"远程中继\s+中继")),
        ("whale", re.compile(r"\bwhale\b", re.IGNORECASE)),
    ]
    for arb_rel in ("app/lib/l10n/app_zh.arb", "app/lib/l10n/app_en.arb"):
        data = json.loads((root / arb_rel).read_text(encoding="utf-8"))
        for k, v in data.items():
            if k.startswith("@") or not isinstance(v, str):
                continue
            for label, pat in arb_bad:
                if pat.search(v):
                    raise RuntimeError(f"门禁自检失败: {arb_rel}:{k} 仍含禁词 {label!r} -> {v!r}")

    guide_dir = root / "docs" / "guide"
    if guide_dir.is_dir():
        for md in guide_dir.rglob("*.md"):
            if "github.com/ccch1mneyyy/" in md.read_text(encoding="utf-8"):
                raise RuntimeError(f"门禁自检失败: {md} 仍含上游 GitHub 链接")


if __name__ == "__main__":
    main()
