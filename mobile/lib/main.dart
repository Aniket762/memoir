import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:memoir/shared/theme.dart';

import 'keyboard_bridge.dart';
import 'core/providers.dart';



void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const ProviderScope(child: MemoirApp()));
}

class MemoirApp extends ConsumerWidget{
  const MemoirApp({super.key});


@override
Widget build(BuildContext, WidgetRef ref){
  final simple = ref.watch(switchedProvider).value?.simpleMode ?? false;
  final locale = ref.watch(localeProvider);
    return MaterialApp(
      title: 'Memoir',
      debugShowCheckedModeBanner: false,
      theme: memoirTheme(simple: simple) as ThemeData,
      locale: locale == null? null: Locale(locale),
      localizationsDelegates: const[
        S.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      supportedLocales: const [Locale('en'), Locale('ar')],
      home: const _Shell(),
      );
}
}

class _Shell extends ConsumerStatefulWidget{
  const _Shell();
  @override
  ConsumerState<_Shell> createState() => _Shellstate();
}

class _Shellstate extends ConsumerState<_Shell>{
  int _tab =0;

  @override
  void initState(){
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) async{
      final pending = await KeyboardBridge.pendingAsk();
      if(pending != null && mounted) {
        final improved = await showAskSheet(context,initialText: pending.text, hostApp: pending.app);
        if(improved != null) await KeyboardBridge.commit(improved);
      }
    });
  }

  @override
  Widget build(BuildContext context){
    final s = S.of(context);
    final simple = ref.watch(switchedProvider).value?.simpleMode ?? false;
    final pages = [const HomeSCreen(), const GraphScreen(), const ReceiptsScreen(), const MeScreen()];
    return Scaffold(
      body:IndexedStack(index: _tab, children: pages),
      bottomNavigationBar: NavigationBar(
      selectedIndex: _tab,
      onDestinationSelected: (i) => setState(()=> _tab = i),
      height : simple? 76:64,
      destinations: [
        NavigationDestination(icon: const Icon(Icons.home_outlined), selectedIcon: const Icon(Icons.home),label: s.tabHome),
        NavigationDestination(icon: const Icon(Icons.hub_outlined), selectedIcon: const Icon(Icons.hub),label: simple? s.myMemories : s.tabGraph),
        NavigationDestination(icon: const Icon(Icons.person_outlined), selectedIcon: const Icon(Icons.person),label: s.tabMe),
      ],
      ),
    );
  }
}




   

// import 'package:flutter/material.dart';
// import 'package:flutter_localizations/flutter_localizations.dart';
// import 'package:flutter_riverpod/flutter_riverpod.dart';
// import 'package:memoir/shared/theme.dart';

// import 'keyboard_bridge.dart';
// import 'core/providers.dart';

// void main() {
//   WidgetsFlutterBinding.ensureInitialized();
//   runApp(const ProviderScope(child: MemoirApp()));
// }

// class MemoirApp extends ConsumerWidget {
//   const MemoirApp({super.key});

//   @override
//   Widget build(BuildContext context, WidgetRef ref) {
//     final simple = ref.watch(switchedProvider).value?.simpleMode ?? false;
//     final locale = ref.watch(localeProvider);

//     return MaterialApp(
//       title: 'Memoir',
//       debugShowCheckedModeBanner: false,
//       theme: memoirTheme(simple: simple), // FIXED: No typecast
//       locale: locale == null ? null : Locale(locale),

//       // REQUIRES: Generated localization file (S).
//       localizationsDelegates: const [
//         // S.delegate,
//         GlobalMaterialLocalizations.delegate,
//         GlobalWidgetsLocalizations.delegate,
//         GlobalCupertinoLocalizations.delegate,
//       ],

//       supportedLocales: const [
//         Locale('en'),
//         Locale('ar'),
//       ],

//       home: const _Shell(),
//     );
//   }
// }

// class _Shell extends ConsumerStatefulWidget {
//   const _Shell();

//   @override
//   ConsumerState<_Shell> createState() => _Shellstate();
// }

// class _Shellstate extends ConsumerState<_Shell> {
//   int _tab = 0;

//   @override
//   void initState() {
//     super.initState();

//     // REQUIRES: KeyboardBridge and showAskSheet implementation.
//     /*
//     WidgetsBinding.instance.addPostFrameCallback((_) async {
//       final pending = await KeyboardBridge.pendingAsk();
//       if (pending != null && mounted) {
//         final improved = await showAskSheet(
//           context,
//           initialText: pending.text,
//           hostApp: pending.app,
//         );
//         if (improved != null) await KeyboardBridge.commit(improved);
//       }
//     });
//     */
//   }

//   @override
//   Widget build(BuildContext context) {
//     // REQUIRES: Generated localization file (S).
//     // final s = S.of(context);

//     final simple = ref.watch(switchedProvider).value?.simpleMode ?? false;

//     // TEMPORARY: Replace with actual screens when ready.
//     final pages = [
//       const _TemporaryScreen(title: 'Home'), // HomeSCreen()
//       const _TemporaryScreen(title: 'Graph'), // GraphScreen()
//       const _TemporaryScreen(title: 'Receipts'), // ReceiptsScreen()
//       const _TemporaryScreen(title: 'Me'), // MeScreen()
//     ];

//     return Scaffold(
//       body: IndexedStack(
//         index: _tab,
//         children: pages,
//       ),

//       bottomNavigationBar: NavigationBar(
//         selectedIndex: _tab,
//         onDestinationSelected: (i) => setState(() => _tab = i),
//         height: simple ? 76 : 64,

//         destinations: [
//           NavigationDestination(
//             icon: const Icon(Icons.home_outlined),
//             selectedIcon: const Icon(Icons.home),
//             label: 'Home', // TODO: s.tabHome
//           ),
//           NavigationDestination(
//             icon: const Icon(Icons.hub_outlined),
//             selectedIcon: const Icon(Icons.hub),
//             label: 'Graph', // TODO: simple ? s.myMemories : s.tabGraph
//           ),
//           NavigationDestination(
//             icon: const Icon(Icons.receipt_long_outlined),
//             selectedIcon: const Icon(Icons.receipt_long),
//             label: 'Receipts',
//           ),
//           NavigationDestination(
//             icon: const Icon(Icons.person_outlined),
//             selectedIcon: const Icon(Icons.person),
//             label: 'Me',
//           ),
//         ],
//       ),
//     );
//   }
// }

// // TEMPORARY: Remove when actual screen widgets are implemented.
// class _TemporaryScreen extends StatelessWidget {
//   final String title;

//   const _TemporaryScreen({required this.title});

//   @override
//   Widget build(BuildContext context) {
//     return Center(
//       child: Text(
//         title,
//         style: Theme.of(context).textTheme.headlineMedium,
//       ),
//     );
//   }
// }
