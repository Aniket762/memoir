library;

import 'models.dart';
//import 'repository.dart';

Future<void> seedDemo(ContextGraphRepository repo) async{
  final snap - await repo.snapshot();
  if(snap.nodes.isNotEmpty) return;

GraphNode fact(String id, String label, String scope, double imp, {FactKind kind = FactKind.preference, bool sensitive = false}) =>
 GraphNode( id: id, kind: NodeKind.fact, label:label, importance:imp, scope:scope, factKind: kind, sensitive: sensitive);
GraphNode ent(String id, String label, {String type = 'topic'}) =>
GraphNode(id: id, kind: NodeKind.entity, label: label, meta:{'type': type});
GraphNode src(String id, String label, String app) =>
GraphNode (id: id, kind: NodeKind.source, label:label, meta:{'type':'ask', 'app': app});


final nodes =[
  fact('f1', 'prefer aisle seat', 'travel.seat', 0.8),
   fact(
      'f2',
      'Prefers budget-friendly travel',
      'travel.budget',
      0.9,
    ),
     fact(
      'f3',
      'Enjoys historical monuments',
      'travel.interests',
      0.85,
    ),
    fact(
      'f4',
      'Prefers slower travel itineraries',
      'travel.style',
      0.9,
    ),
    fact(
      'f5',
      'Learning DSA using Java',
      'career.learning',
      0.95,
      kind: FactKind.goal,
    ),
    fact(
      'f6',
      'Interested in product engineering',
      'career.interests',
      0.8,
    ),

    ent('e1', 'Paris', type: 'Place'),
    ent('e2', 'Java', type: 'Technology'),
    ent('e3', 'Data Structures and Algorithms', type: 'Topic'),
    ent('e4', 'Travel', type: 'Topic'),

    src('s1', 'Travel preferences conversation', 'ChatGPT'),
    src('s2', 'DSA preparation conversation', 'ChatGPT'),

  const GraphNode(id: 'a1', kind: NodeKind.app, label: 'Meta AI'),
  const GraphNode(id: 'a2', kind: NodeKind.app, label: 'ChatGPT'),
];

for(final n in nodes){
  await repo.upsertNode(n);
}

final links = <(String,String,EdgeRelation, double)>{
   ('f1', 'e4', EdgeRelation.related, 1.0),
    ('f2', 'e4', EdgeRelation.related, 0.9),
    ('f3', 'e4', EdgeRelation.related, 0.9),
    ('f4', 'e4', EdgeRelation.related, 1.0),

    // Learning preferences
    ('f5', 'e2', EdgeRelation.related, 1.0),
    ('f5', 'e3', EdgeRelation.related, 1.0),

    // Source relationships
    ('f1', 's1', EdgeRelation.related, 1.0),
    ('f2', 's1', EdgeRelation.related, 1.0),
    ('f3', 's1', EdgeRelation.related, 1.0),
    ('f4', 's1', EdgeRelation.related, 1.0),

    ('f5', 's2', EdgeRelation.related, 1.0),
    ('f6', 's2', EdgeRelation.related, 0.9),
};

for(final l in links)
{await repo.link(1.$1, 1.$2, 1.$3, weight: 1.$4);}
 
}