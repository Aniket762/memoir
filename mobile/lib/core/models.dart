library;

import 'package:material_ui/material_ui.dart';
enum NodeKind { fact, entity, source, app}

enum FactKind {preference, identity, relationship, event, business}

enum ScopeGroup {identity, travel, work,family,health,money,general}

extension ScopeGroupX on ScopeGroup{
  bool get isSensitive => this == ScopeGroup.health || this == ScopeGroup.money;

  static ScopeGroup fromScope(String scope){
    final head = scope.split('.').first;
    return ScopeGroup.values.firstWhere(
      (g) => g.name == head,
      orElse: ()=> ScopeGroup.general,
    );
  }
}

enum Retention {session, week, unDeleted}

enum EdgeRelation {related, mentions, derivedFrom, supersedes, sharedWith, belongsTo}

extension EdgeRelationX on EdgeRelation{
  String get db => switch (this){
    EdgeRelation.related => 'related',
    EdgeRelation.mentions => 'mentions',
    EdgeRelation.derivedFrom => 'derived_from',
    EdgeRelation.supersedes => 'supersedes',
    EdgeRelation.sharedWith => 'shared_with',
    EdgeRelation.belongsTo => 'belongs_to',
  };

  static EdgeRelation fromDb(String s) =>
  EdgeRelation.values.firstWhere((r) => r.db == s, orElse: () => EdgeRelation.related);
}

class GraphNode{
  const GraphNode({
    required this.id,
    required this.kind,
    required this.label,
    this.importance = 0.5,
    this.confidence = 0.7,
    this.scope = 'general',
    this.factKind,
    this.sensitive = false,
    this.retention = Retention.unDeleted,
    this.supersededBy,
    this.createdAt,
    this.lastUsedAt,
    this.updatedAt,
    this.useCount =0,
    this.meta = const{},
  });

  final String id;
  final NodeKind kind;
  final String label;
  final double importance;
  final double confidence;
  final String scope;
  final FactKind? factKind;
  final bool sensitive;
  final Retention retention;
  final String? supersededBy;
  final DateTime? createdAt;
  final DateTime? lastUsedAt;
  final DateTime? updatedAt;

  final int useCount;
  final Map<String,String> meta;

  bool get isFact => kind == NodeKind.fact;
  ScopeGroup get scopeGroup => ScopeGroupX.fromScope(scope);

  GraphNode copyWith({
    String? label,
    double? importance,
    String? scope,
    bool?sensitive,
    Retention? retention,
    String? supersededBy,
    int? useCount,
    DateTime? lastUsedAt,
    DateTime? updatedAt,
  }) =>
   GraphNode(
      id: id, 
      kind: kind,
      label: label ?? this.label,
      importance: importance ?? this.importance,
      scope: scope ?? this.scope,
      factKind: factKind,
      sensitive: sensitive?? this.sensitive,
      retention: retention?? this.retention,
      supersededBy: supersededBy?? this.supersededBy,
      createdAt: createdAt,
      lastUsedAt: lastUsedAt?? this.lastUsedAt,
      updatedAt: updatedAt?? this.updatedAt,
      useCount: useCount?? this.useCount,
      meta: meta,
    );
}

class GraphEdge{
  const GraphEdge({
    required this.id,
    required this.src,
    required this.dst,
    required this.relation,
    this.weight = 1.0,
    this.createdByUser = false,
    this.updatedAt,
  });

   final String id;
   final String src;
   final String dst;
   final EdgeRelation relation;
   final double weight;
   final bool createdByUser;
   final DateTime? updatedAt;

   bool touches( String nodeId) => src == nodeId || dst == nodeId;
   String other (String nodeId) => src == nodeId ? dst : src;

}

enum ReceiptAction {read, write, share, delete, restore, rule}

class Receipt{
  const Receipt({
    required this.id,
    required this.at,
    required this.controller,
    required this.action,
    required this.summary,
    this.factIds = const[],
    this.scopes = const[],
  });

  final String id;
  final DateTime at;
  final String controller;
  final ReceiptAction action;
  final String summary;
  final List<String> factIds;
  final List<String> scopes;
}

class Tombstone{
  const Tombstone({
    required this.targetId,
    required this.targetType,
    required this.contentHash,
    required this.deletedAt,
    this.reason = 'user',
    });
    final String targetId;
    final String targetType; // fact | edge | entity
    final String contentHash;
    final DateTime deletedAt;
    final String reason;
}

/// The three switches, plus the two cloud opt-ins. Nothing el

class Switches {
  const Switches({
    this.retention = Retention.week,
    this.knowledge = const {
    ScopeGroup.identity: true,
    ScopeGroup.travel: true,
    ScopeGroup.work: true,
    ScopeGroup.family: false,
    ScopeGroup.health: false,
    ScopeGroup.money: false,
    ScopeGroup.general: true,
    },
    this.receiptsVisibleToFamily = false,
    this.simpleMode = false,
    this.readBack = false,
    this.cloudAssist = false,
    this.cloudSync = false,
  });

final Retention retention;
final Map<ScopeGroup, bool> knowledge;
final bool receiptsVisibleToFamily;
final bool simpleMode;
final bool readBack;
final bool cloudAssist;
final bool cloudSync;

bool allows(ScopeGroup g) => knowledge[g] ?? false;

  Switches copyWith({
    Retention? retention,
    Map<ScopeGroup, bool>? knowledge,
    bool? receiptsVisibleToFamily,
    bool? simpleMode,
    bool? readBack,
    bool? cloudAssist,
    bool? cloudSync,
  })=>
    Switches(
      retention: retention?? this.retention,
      knowledge: knowledge ?? this.knowledge,
      receiptsVisibleToFamily: receiptsVisibleToFamily ?? this.receiptsVisibleToFamily,
      simpleMode: simpleMode ?? this.simpleMode,
      readBack: readBack ?? this.readBack,
      cloudAssist: cloudAssist ?? this.cloudAssist,
      cloudSync: cloudSync ?? this.cloudSync,
    );

}

class AppGrant{
  const AppGrant({
    required this.appId,
    required this.name,
    required this.allowedGroups,
    this.readCount =0,
    this.neverShareFactIds = const {},
  });

  final String appId;
  final String name;
  final Set<ScopeGroup> allowedGroups;
  final int readCount;
  final Set<String> neverShareFactIds;
}

class Undoable{
  Undoable({
    required this.message,
    required this.undo,
    required this.window,
  });
  final String message;
  final Future<void> Function() undo;
  final Duration window;
}