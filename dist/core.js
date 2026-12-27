/* BeforeShare: local-only rule detection. Never sends or stores input. */
(function(root){
"use strict";
const TYPES={email:"Email",phone:"Phone",card:"Payment card",iban:"IBAN",ip:"IP address",secret:"Secret / credential",id:"Identifier",custom:"Custom term"};
const digits=s=>s.replace(/[٠-٩]/g,c=>String(c.charCodeAt(0)-1632)).replace(/[۰-۹]/g,c=>String(c.charCodeAt(0)-1776));
function luhn(s){const d=digits(s).replace(/\D/g,"");if(d.length<13||d.length>19||/^([0-9])\1+$/.test(d))return false;let sum=0;for(let i=d.length-1,j=0;i>=0;i--,j++){let v=+d[i];if(j%2){v*=2;if(v>9)v-=9;}sum+=v;}return sum%10===0;}
function ibanValid(value){let s=value.replace(/\s/g,"").toUpperCase();if(s.length<15||s.length>34||! /^[A-Z]{2}[0-9]{2}[A-Z0-9]+$/.test(s))return false;s=s.slice(4)+s.slice(0,4);let n=0;for(const ch of s){const d=ch>="A"&&ch<="Z"?String(ch.charCodeAt(0)-55):ch;for(const c of d)n=(n*10+Number(c))%97;}return n===1;}
const specs=[
 {type:"secret",re:/\b(?:sk-(?:proj-|ant-api\d\d-)?[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9-]{12,}|AIza[A-Za-z0-9_-]{30,}|eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)\b/g},
 {type:"secret",re:/(?:password|passwd|api[_ -]?key|secret|access[_ -]?token|mot de passe|كلمة السر)\s*[:=]\s*["']?([^\s"'\x60,;]{4,})/giu,group:1},
 {type:"email",re:/[A-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Z0-9-]+(?:\.[A-Z0-9-]+)+/gi},
 {type:"iban",re:/\b[A-Z]{2}[0-9]{2}(?:[ ]?[A-Z0-9]){11,30}\b/g,validate:ibanValid},
 {type:"card",re:/(?<![0-9٠-٩۰-۹])(?:[0-9٠-٩۰-۹][ -]?){12,18}[0-9٠-٩۰-۹](?![0-9٠-٩۰-۹])/g,validate:luhn},
 {type:"ip",re:/\b(?:\d{1,3}\.){3}\d{1,3}\b/g,validate:v=>v.split(".").every(n=>Number(n)<=255)},
 {type:"id",re:/(?:CIN|CNIE|national\s+id|passport(?:\s+number)?|identity\s+number|بطاقة\s+التعريف|رقم\s+الجواز)\s*[:#=]\s*([\p{L}\p{N}-]{4,20})/giu,group:1},
 {type:"phone",re:/(?<![\p{L}\p{N}])(?:\+|00)?[0-9٠-٩۰-۹][0-9٠-٩۰-۹ ()\u00A0.-]{6,20}[0-9٠-٩۰-۹](?![\p{L}\p{N}])/gu,validate:v=>{const t=digits(v), d=t.replace(/\D/g,"");return d.length>=8&&d.length<=15&&!/^\d{4}[-.]\d{2}[-.]\d{2}$/.test(t)&&!/^(?:\d{2}[./-]){2}\d{4}$/.test(t);}}
];
const escapeReg=s=>s.replace(/[.*+?^${}()|[\]\\]/g,"\\$&");
function find(text,custom=[]){if(typeof text!=="string"||text.length>100000)throw new Error("Text must be at most 100,000 characters.");const all=[];let i=0;
function push(start,value,type,priority){if(value.length>0)all.push({start,end:start+value.length,value,type,priority,index:i++});}
for(let p=0;p<specs.length;p++){const s=specs[p],re=new RegExp(s.re.source,s.re.flags);for(const m of text.matchAll(re)){const v=s.group?m[s.group]:m[0];if(!s.validate||s.validate(v))push(m.index+(s.group?m[0].lastIndexOf(v):0),v,s.type,p);if(all.length>=3000)throw new Error("Too many matches. Split your text into smaller sections.");}}
for(const term of Array.from(new Set(custom.map(x=>x.trim()).filter(Boolean))).slice(0,50)){if(term.length>200)continue;for(const m of text.matchAll(new RegExp(escapeReg(term),"giu"))){push(m.index,m[0],"custom",-1);if(all.length>=3000)throw new Error("Too many matches. Split your text into smaller sections.");}}
const accepted=[];for(const x of all.sort((a,b)=>a.priority-b.priority||b.value.length-a.value.length||a.start-b.start)){if(!accepted.some(y=>x.start<y.end&&y.start<x.end))accepted.push(x);}
return accepted.sort((a,b)=>a.start-b.start).map((x,i)=>({id:i,start:x.start,end:x.end,type:x.type,value:x.value}));}
function sanitize(text,matches,excluded=new Set(),mode="token"){let last=0,output="",map={},seen=new Map(),seq={},reserved=new Set();for(const m of matches){let replacement;if(mode==="mask"){replacement="[REDACTED_"+m.type.toUpperCase()+"]";}else{const key=m.type+"\u0000"+m.value;replacement=seen.get(key);if(!replacement){do{seq[m.type]=(seq[m.type]||0)+1;replacement="["+m.type.toUpperCase()+"_"+seq[m.type]+"]";}while(text.includes(replacement)||reserved.has(replacement));seen.set(key,replacement);reserved.add(replacement);}}if(excluded.has(m.id))continue;output+=text.slice(last,m.start);if(mode==="token")map[replacement]=m.value;output+=replacement;last=m.end;}output+=text.slice(last);return {output,map};}
function restore(text,map){let count=0;const output=text.replace(/\[(?:EMAIL|PHONE|CARD|IBAN|IP|SECRET|ID|CUSTOM)_\d+\]/g,token=>{if(Object.hasOwn(map,token)){count++;return map[token];}return token;});return {output,count};}
const api={TYPES,find,sanitize,restore,luhn,ibanValid};if(typeof module==="object"&&module.exports)module.exports=api;else root.BeforeShare=api;
})(globalThis);
