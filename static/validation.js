/* Regras de interface testáveis também no Node.js. O servidor continua soberano. */
(function (root) {
    'use strict';
    function quantidadeValida(value) {
        return /^\d+$/.test(String(value)) && Number.isSafeInteger(Number(value)) && Number(value)>0 && Number(value)<=1000000000;
    }
    function validarItens(items) {
        const totals=new Map();
        items.forEach(item=>{
            if(item.produto && quantidadeValida(item.quantidade)) {
                totals.set(item.produto,(totals.get(item.produto)||0)+Number(item.quantidade));
            }
        });
        return items.map(item=>{
            const total=totals.get(item.produto)||0;
            let erro='', aviso='';
            if(!item.produto) erro='Nenhum produto ativo disponível.';
            else if(!quantidadeValida(item.quantidade)) erro='Informe uma quantidade inteira positiva (até 1 bilhão).';
            else if(total>1000000000) erro='A quantidade total deste produto excede o limite de 1 bilhão.';
            else if(total>Number(item.saldo)) erro=`Estoque insuficiente: disponível ${item.saldo} ${item.unidade}; solicitado ${total} no total.`;
            else if(item.minimo!=='' && item.minimo!==undefined && item.minimo!==null && Number(item.saldo)-total<=Number(item.minimo)) aviso='Atenção: após o consumo, este produto atingirá o estoque mínimo.';
            return {total,erro,aviso};
        });
    }
    function createGate() {
        let locked=false;
        return {get busy(){return locked;}, acquire(){if(locked)return false; locked=true; return true;}, release(){locked=false;}};
    }
    const api={quantidadeValida,validarItens,createGate};
    if(typeof module!=='undefined' && module.exports) module.exports=api;
    else root.ScaliburValidation=api;
})(typeof window!=='undefined'?window:globalThis);
