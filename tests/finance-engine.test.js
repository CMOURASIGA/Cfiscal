"use strict";
const {test}=require("node:test");
const assert=require("node:assert/strict");
const {calculate}=require("../web/finance-engine.js");
test("custos distintos de receita e resultado mensal para dois anexos",()=>{
  const a=calculate({revenue:13000,cost:3000,margin:.05,rate:.06});
  const b=calculate({revenue:13000,cost:3000,margin:.05,rate:.155});
  assert.equal(a.status,"ok");assert.equal(a.estimatedTax,780);
  assert.equal(a.profit,9220);assert.equal(a.actualMargin,70.92);
  assert.equal(a.targetPrice,3370.79);
  assert.equal(b.estimatedTax,2015);assert.equal(b.profit,7985);
  assert.equal(b.targetPrice,3773.58);
});
test("custos iguais ao faturamento podem gerar perda, sem bloquear hipótese",()=>{
  const r=calculate({revenue:13000,cost:13000,margin:.05,rate:.06});
  assert.equal(r.profit,-780);assert.equal(r.targetPrice,14606.74);
});
test("dados ausentes e valores inválidos não criam resultado fictício",()=>{
  assert.equal(calculate({revenue:13000,cost:"",margin:.05,rate:.06}).status,"missing");
  assert.equal(calculate({revenue:13000,cost:-1,margin:.05,rate:.06}).status,"invalid");
  assert.equal(calculate({revenue:13000,cost:100,margin:1,rate:.06}).status,"invalid");
});
