const u = db.getSiblingDB('botoev_5');
for (let i=1; i<=3; i++) {
    u.grade_sheets.updateOne({_id:i}, {$set:{'entries.0.grade':6-i}});
}
function averageGrade(from,to) {
    if (from >= to) throw new Error('Invalid period');
    return u.grade_sheets.aggregate([
        {$match:{assessed_on:{$gte:from,$lt:to}}},
        {$unwind:'$entries'},
        {$facet:{metric:[
            {$group:{_id:null,average:{$avg:{$toDecimal:'$entries.grade'}},
                     grades:{$sum:1}}}
        ]}},
        {$project:{_id:0,
            average_grade:{$ifNull:[
                {$trunc:[{$add:[{$arrayElemAt:['$metric.average',0]},
                    NumberDecimal('0.005')]},2]},
                NumberDecimal('0.00')]},
            grades:{$ifNull:[{$arrayElemAt:['$metric.grades',0]},0]}
        }}
    ]).toArray()[0];
}
print('Средняя оценка за ноябрь 2026');
const november=averageGrade(ISODate('2026-11-01'),ISODate('2026-12-01'));
printjson(november);
print('Пустой период');
const empty=averageGrade(ISODate('2026-10-01'),ISODate('2026-11-01'));
printjson(empty);
if (november.average_grade.toString() !== '4.00' &&
    november.average_grade.toString() !== '4') throw new Error('Metric mismatch');
if (november.grades!==3 || empty.grades!==0) throw new Error('Count mismatch');
print('Средние оценки по студентам');
printjson(u.grade_sheets.aggregate([
    {$unwind:'$entries'},
    {$group:{_id:'$entries.student_id',average_grade:{$avg:'$entries.grade'}}},
    {$sort:{_id:1}}
]).toArray());
print('Проверки MongoDB пройдены');
print('METRICS_JSON='+EJSON.stringify({november:november,empty:empty}));
