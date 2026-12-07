library;

import 'package:flutter/services.dart';

class KeyboardBridge {
  static const _channel = MethodChannel('ai.memoir/keyboard');

  static Future<({String text, String app})?> pendingAsk() async {
    try{
      final m = await _channel.invokeMapMethod<String,String>('pendingAsk');
      if(m == null || m['text'] == null) return null;
      return (text: m['text']!, app:m['app'] ?? 'Unknown app');
    } on MissingPluginException{
      return null;
    }
  }

  static Future<void> commit(String improved) async{
    try{
      await _channel.invokeMethod('commit', {'text': improved});
    }on MissingPluginException{
      /////
    }

  }
}

