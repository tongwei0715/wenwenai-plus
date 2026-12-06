// WENWEN_LAUNCH_LOGO_ANIMATION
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
