const test=require('node:test');
const assert=require('node:assert/strict');
const {quantidadeValida,validarItens,createGate}=require('../static/validation.js');
const item=(q,p='P005',saldo=68,minimo=10)=>({produto:p,quantidade:q,saldo,unidade:'un',minimo});
test('quantidade inteira positiva; rejeita vazio, decimal, negativo, expoente e excesso',()=>{
    for(const v of ['','0','-1','1.5','1e3','1000000001']) assert.equal(quantidadeValida(v),false);
    for(const v of ['1','68','1000000000']) assert.equal(quantidadeValida(v),true);
});
test('saldo insuficiente retorna aviso com valores e nenhuma mutação',()=>{
    const original=item('70'); const copy={...original}; const [r]=validarItens([original]); assert.match(r.erro,/disponível 68 un; solicitado 70/); assert.deepEqual(original,copy);
});
test('quantidades do mesmo produto são somadas antes de validar',()=>{
    const rs=validarItens([item('40'),item('30')]); assert.deepEqual(rs.map(r=>r.total),[70,70]); assert.ok(rs.every(r=>r.erro.includes('70 no total')));
});
test('produtos diferentes não somam saldos entre si',()=>{
    const rs=validarItens([item('40'),item('40','P002')]); assert.ok(rs.every(r=>!r.erro && r.total===40));
});
test('saldo igual ao mínimo gera aviso sem bloquear operação',()=>{
    const [r]=validarItens([item('58')]); assert.equal(r.erro,''); assert.match(r.aviso,/estoque mínimo/);
    assert.equal(validarItens([item('58','P005',68,'')])[0].aviso,'');
});
test('ausência de produto, quantidade inválida e limite agregado são sinalizados',()=>{
    assert.match(validarItens([item('1','')])[0].erro,/Nenhum produto/);
    assert.match(validarItens([item('0')])[0].erro,/inteira positiva/);
    assert.match(validarItens([item('600000000','P',2000000000),item('600000000','P',2000000000)])[0].erro,/limite/);
});
test('gate bloqueia segundo envio até terminar o primeiro',()=>{
    const g=createGate(); assert.equal(g.acquire(),true); assert.equal(g.busy,true); assert.equal(g.acquire(),false); g.release(); assert.equal(g.busy,false); assert.equal(g.acquire(),true);
});
