import 'package:flutter/material.dart';

class MemoirColors{
  static const bg = Color(0xFF0A0C10);
  static const card = Color(0xFF141821);
  static const card2 = Color(0xFF1B2029);
  static const line = Color(0xFF23283A);
  static const text = Color(0xFFEEF1F7);
  static const text2 = Color(0xFFC9D0DC);
  static const muted = Color(0xFF8B93A3);

  static const fact = Color(0xFF4C8DFF);
  static const topic = Color(0xFF2BC08F);
  static const source = Color(0xFFE0A030);
  static const app = Color(0xFFA697FF);
  static const sensitive = Color(0xFFFFB454);
  static const edge = Color(0xFF3B4252);
  static const  edgeHighlight = Color(0xFFFF5D9E);
  static const danger = Color(0xFFD03B3B);
}

ThemeData memoirTheme({bool simple = false}){
  final base = ThemeData.dark(useMaterial3: true);
  final scale = simple ? 1.18 : 1.0;

  return base.copyWith(
    scaffoldBackgroundColor: MemoirColors.bg,
    colorScheme: base.colorScheme.copyWith(
      primary: MemoirColors.fact,
      surface: MemoirColors.card,
      error: MemoirColors.danger
    ),
    textTheme: base.textTheme.apply(fontSizeFactor: scale, bodyColor: MemoirColors.text, displayColor: MemoirColors.text),
    cardTheme: const CardThemeData(color: MemoirColors.card, elevation:0, shape:RoundedRectangleBorder(borderRadius: BorderRadius.all(Radius.circular(14)))),
    bottomSheetTheme: const BottomSheetThemeData(backgroundColor: MemoirColors.card, shape: RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(22)))),
    chipTheme: base.chipTheme.copyWith(backgroundColor: MemoirColors.card, side: const BorderSide(color: MemoirColors.line),labelStyle: const TextStyle(color: MemoirColors.text2, fontSize: 12 )),
    filledButtonTheme: FilledButtonThemeData(
      style:FilledButton.styleFrom(
        minimumSize: Size.fromHeight(simple? 60:48),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
        textStyle: TextStyle(fontWeight:  FontWeight.w800, fontSize: simple? 18:15),
        ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        minimumSize: Size.fromHeight(simple? 56:46),
        shape: RoundedRectangleBorder(borderRadius: BorderRadiusGeometry.circular(14)),
        side: const BorderSide(color: MemoirColors.line),
        foregroundColor: MemoirColors.text,
      ),
    ),
    navigationBarTheme: NavigationBarThemeData(
      backgroundColor: MemoirColors.bg,
      indicatorColor: MemoirColors.fact.withValues(alpha: 0.18),
      labelTextStyle: WidgetStateProperty.all(const TextStyle(fontSize: 11, color: MemoirColors.text2))
    ),
  );
}

Color kindColor(dynamic kind){
  switch (kind.toString()){
    case 'NodeKind.fact': return MemoirColors.fact;
    case 'NodeKind.entity': return MemoirColors.topic;
    case 'NodeKind.source': return MemoirColors.source;
    case 'NodeKind.app': return MemoirColors.app;
  }
  return MemoirColors.muted;
}