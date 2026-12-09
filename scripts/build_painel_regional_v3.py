#!/usr/bin/env python3
"""
Build script for OPER_OPSUL - Painel Regional Blitz de SMS v3.

Reads the live v2 single-file React/Vite WebResource HTML
(`opsul_painel_regional_blitz_v2_live.html`) and deterministically patches it
to produce `opsul_painel_regional_blitz_v3.html` with:
  - Updated title and v3 header version badge
  - Preserved W1() fields for 100% parity on Pages 1-3
  - Added raw multi-item non-conformity fields (`rawFailedItems`, `rawEpiNok`,
    `rawPecaNok`, `isNonPersonTerminal`) decoded from both embedded `Wu`
    bitmask5 and live Dataverse/API booleans
  - New Page 4 (`PAGE4`): "Pág. 4 · Não Conformes" ("Não Conformes por Pessoa")
    with Por Base & Por Blitz views, KPI strip, interactive SVG/CSS horizontal
    bar chart, clickable Base summary, sortable/expandable tables, quick filters
    synchronized with global header filters, and dedicated UTF-8 BOM CSV export
  - Dedicated scoped `<style id="opsul-p4-styles">` block (zero reliance on
    Tailwind classes absent from the v2 bundle)

Does NOT modify the input file or publish anything to Dataverse/Azure.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_INPUT = Path(
    r"C:\Users\CE9X\.gemini\antigravity-cli\brain"
    r"\c34b8e4a-539a-470e-8f8b-8377e80a32d7\scratch\blitz_audit"
    r"\opsul_painel_regional_blitz_v2_live.html"
)
DEFAULT_OUTPUT = Path(
    r"C:\Users\CE9X\repos-powerautomate-vibra\vibra-oper-opsul-blitz-sms"
    r"\webresources\opsul_painel_regional_blitz_v3.html"
)

P4_STYLES = r"""<style id="opsul-p4-styles">
/* OPER_OPSUL Painel Regional v3 - Scoped Page 4 Styles (Vibra Design System) */
.p4-ver-tag{display:inline-flex;align-items:center;padding:1px 7px;margin-left:6px;border-radius:999px;background:#FEDC00;color:#004415;font-size:10.5px;font-weight:800;letter-spacing:.03em;vertical-align:middle;border:1px solid #E5C500}
.p4-root{display:flex;flex-direction:column;gap:14px}
.p4-kpi-grid{display:grid;grid-template-columns:repeat(1,minmax(0,1fr));gap:12px}
@media(min-width:640px){.p4-kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(min-width:1024px){.p4-kpi-grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
.p4-kpi-card{background:#fff;border:1px solid #DCE7D5;border-radius:16px;padding:14px 16px;box-shadow:0 2px 10px #00441508;display:flex;flex-direction:column;justify-content:space-between;gap:8px;transition:border-color .18s,box-shadow .18s}
.p4-kpi-card:hover{border-color:#c5d9ba;box-shadow:0 6px 20px #0044150d}
.p4-kpi-card--crit{border-left:4px solid #D92D20}
.p4-kpi-card--alto{border-left:4px solid #F07B00}
.p4-kpi-card--vd{border-left:4px solid #004415}
.p4-kpi-card--vg{border-left:4px solid #268200}
.p4-kpi-top{display:flex;align-items:center;justify-content:space-between;gap:8px}
.p4-kpi-label{font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.05em;color:#55665A}
.p4-kpi-pill{display:inline-flex;align-items:center;gap:4px;padding:2px 8px;border-radius:999px;font-size:10.5px;font-weight:800;white-space:nowrap}
.p4-kpi-pill--crit{background:#FEF3F2;color:#B42318;border:1px solid #FECDCA}
.p4-kpi-pill--alto{background:#FFFAEB;color:#B54708;border:1px solid #FEDF89}
.p4-kpi-pill--vd{background:#004415;color:#FEDC00}
.p4-kpi-pill--soft{background:#F2F7EE;color:#004415;border:1px solid #DCE7D5}
.p4-kpi-val-row{display:flex;align-items:baseline;justify-content:space-between;gap:8px;flex-wrap:wrap}
.p4-kpi-val{font-size:26px;font-weight:800;line-height:1.1;color:#0B2A14}
.p4-kpi-val--crit{color:#D92D20}
.p4-kpi-sub{font-size:11.5px;font-weight:600;color:#55665A}
.p4-kpi-foot{font-size:11px;font-weight:600;color:#55665A;padding-top:6px;border-top:1px dashed #E2ECE0;display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap}
.p4-kpi-foot strong{color:#004415;font-weight:800}

/* Control bar */
.p4-ctrl-card{background:#fff;border:1px solid #DCE7D5;border-radius:16px;padding:14px 16px;box-shadow:0 2px 10px #00441508;display:flex;flex-direction:column;gap:11px}
.p4-ctrl-row{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px}
.p4-ctrl-left{display:flex;flex-wrap:wrap;align-items:center;gap:10px}
.p4-ctrl-right{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.p4-seg{display:inline-flex;align-items:center;background:#F2F7EE;padding:3px;border-radius:12px;border:1px solid #DCE7D5;gap:2px}
.p4-seg-btn{display:inline-flex;align-items:center;gap:6px;padding:7px 14px;border-radius:9px;font-size:12px;font-weight:800;color:#55665A;cursor:pointer;transition:all .15s;border:none;background:transparent;white-space:nowrap}
.p4-seg-btn:hover{color:#0B2A14;background:#E6F0DF}
.p4-seg-btn.is-active{background:#004415;color:#FEDC00;box-shadow:0 2px 6px #00441530}
.p4-seg-sm .p4-seg-btn{padding:4px 10px;font-size:11px;border-radius:7px}

.p4-search-wrap{position:relative;display:inline-flex;align-items:center}
.p4-search-ico{position:absolute;left:10px;color:#55665A;pointer-events:none;width:14px;height:14px}
.p4-search-input{width:230px;padding:6px 28px 6px 30px;border-radius:9px;border:1px solid #DCE7D5;background:#FAFCF8;color:#0B2A14;font-size:12px;font-weight:600;outline:none;transition:border-color .15s,background-color .15s}
.p4-search-input:focus{border-color:#004415;background:#fff}
.p4-search-clear{position:absolute;right:7px;display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;border-radius:999px;color:#55665A;cursor:pointer;border:none;background:transparent}
.p4-search-clear:hover{background:#E2ECE0;color:#0B2A14}
.p4-select{padding:6px 10px;border-radius:9px;border:1px solid #DCE7D5;background:#fff;color:#0B2A14;font-size:12px;font-weight:600;cursor:pointer;outline:none;max-width:240px}
.p4-select:focus{border-color:#004415}
.p4-btn{display:inline-flex;align-items:center;gap:6px;padding:6px 12px;border-radius:9px;font-size:12px;font-weight:700;cursor:pointer;transition:all .15s;border:1px solid #DCE7D5;background:#fff;color:#004415;white-space:nowrap}
.p4-btn:hover{background:#F2F7EE;border-color:#004415}
.p4-btn--primary{background:#004415;color:#FEDC00;border-color:#004415}
.p4-btn--primary:hover{background:#268200;color:#fff;border-color:#268200}
.p4-btn--warn{background:#FEDC00;color:#0B2A14;border-color:#E5C500}
.p4-btn--warn:hover{filter:brightness(.95)}
.p4-btn--xs{padding:3px 9px;font-size:11px;border-radius:7px}

/* Filter strips */
.p4-strip{display:flex;align-items:center;gap:6px;padding-top:9px;border-top:1px solid #EFF5EC;overflow-x:auto;flex-wrap:wrap}
.p4-strip-label{font-size:10.5px;font-weight:800;text-transform:uppercase;letter-spacing:.04em;color:#55665A;margin-right:4px;white-space:nowrap;display:inline-flex;align-items:center;gap:4px}
.p4-pill{display:inline-flex;align-items:center;gap:5px;padding:4px 10px;border-radius:999px;font-size:11px;font-weight:700;cursor:pointer;transition:all .15s;border:1px solid #DCE7D5;background:#F2F7EE;color:#0B2A14;white-space:nowrap}
.p4-pill:hover{background:#E2ECE0;border-color:#B1D8A0}
.p4-pill.is-active{background:#004415;color:#FEDC00;border-color:#004415;box-shadow:0 1px 4px #0044152e}
.p4-pill-cnt{display:inline-flex;align-items:center;justify-content:center;padding:1px 6px;border-radius:999px;font-size:10px;font-weight:800;background:#fff;color:#004415}
.p4-pill.is-active .p4-pill-cnt{background:#FEDC00;color:#004415}
.p4-pill-cnt--crit{background:#FEF3F2;color:#B42318;border:1px solid #FECDCA}
.p4-pill.is-active .p4-pill-cnt--crit{background:#FEDC00;color:#0B2A14;border-color:#FEDC00}
.p4-active-chip{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:999px;background:#004415;color:#FEDC00;font-size:11px;font-weight:800}
.p4-active-chip button{display:inline-flex;align-items:center;justify-content:center;width:16px;height:16px;border-radius:999px;background:#ffffff24;color:#FEDC00;border:none;cursor:pointer}
.p4-active-chip button:hover{background:#FEDC00;color:#004415}

/* Main layouts */
.p4-two-col{display:grid;grid-template-columns:repeat(1,minmax(0,1fr));gap:14px}
@media(min-width:1024px){.p4-two-col{grid-template-columns:7fr 5fr}}
.p4-card{background:#fff;border:1px solid #DCE7D5;border-radius:16px;padding:16px;box-shadow:0 2px 10px #00441508;display:flex;flex-direction:column;gap:12px}
.p4-card-hdr{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px}
.p4-card-title-wrap{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.p4-card-title{font-size:13.5px;font-weight:800;color:#0B2A14;margin:0}
.p4-card-sub{font-size:11px;font-weight:600;color:#55665A}

/* Horizontal bar chart */
.p4-bars{display:flex;flex-direction:column;gap:7px}
.p4-bar-row{display:grid;grid-template-columns:22px minmax(120px,190px) 1fr auto;align-items:center;gap:8px;padding:5px 8px;border-radius:10px;border:1px solid #EFF5EC;background:#FAFCF8;cursor:pointer;transition:all .15s}
.p4-bar-row:hover{background:#F2F7EE;border-color:#B1D8A0}
.p4-bar-row.is-selected{background:#004415;border-color:#004415;color:#fff;box-shadow:0 4px 12px #00441533}
.p4-bar-rank{font-size:10.5px;font-weight:800;color:#55665A;text-align:right}
.p4-bar-row.is-selected .p4-bar-rank{color:#FEDC00}
.p4-bar-person{min-width:0;display:flex;flex-direction:column;gap:1px}
.p4-bar-name{font-size:12px;font-weight:700;color:#0B2A14;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.p4-bar-row.is-selected .p4-bar-name{color:#fff}
.p4-bar-meta{font-size:10px;font-weight:700;color:#55665A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.p4-bar-row.is-selected .p4-bar-meta{color:#DCE7D5}
.p4-bar-track{height:18px;background:#EBF3E6;border-radius:999px;overflow:hidden;border:1px solid #DCE7D5;position:relative}
.p4-bar-row.is-selected .p4-bar-track{background:#ffffff20;border-color:#ffffff33}
.p4-bar-fill{height:100%;border-radius:999px;background:linear-gradient(90deg,#004415 0%,#268200 100%);transition:width .25s ease}
.p4-bar-row.is-top .p4-bar-fill{background:linear-gradient(90deg,#B42318 0%,#D92D20 100%)}
.p4-bar-row.is-selected .p4-bar-fill{background:linear-gradient(90deg,#FEDC00 0%,#FFE95C 100%)}
.p4-bar-nums{display:flex;align-items:center;gap:6px;white-space:nowrap}
.p4-bar-nc{padding:2px 8px;border-radius:999px;background:#004415;color:#FEDC00;font-size:11px;font-weight:800}
.p4-bar-row.is-selected .p4-bar-nc{background:#FEDC00;color:#004415}
.p4-bar-pct{font-size:10.5px;font-weight:700;color:#55665A;min-width:44px;text-align:right}
.p4-bar-row.is-selected .p4-bar-pct{color:#fff}

/* Tables */
.p4-table-wrap{overflow-x:auto;max-height:540px;overflow-y:auto;border:1px solid #EFF5EC;border-radius:12px}
.p4-table-wrap--compact{max-height:385px}
.p4-table{width:100%;border-collapse:collapse;font-size:12px}
.p4-table thead th{position:sticky;top:0;z-index:5;background:#F2F7EE;color:#004415;font-size:10.5px;font-weight:800;text-transform:uppercase;letter-spacing:.03em;padding:8px 10px;border-bottom:1px solid #DCE7D5;white-space:nowrap;text-align:left}
.p4-table thead th.is-num{text-align:right}
.p4-table thead th.is-center{text-align:center}
.p4-table thead th.is-sortable{cursor:pointer;user-select:none}
.p4-table thead th.is-sortable:hover{background:#E6F0DF}
.p4-table thead th.is-col-hi{background:#004415;color:#FEDC00}
.p4-table tbody td{padding:8px 10px;border-bottom:1px solid #EFF5EC;vertical-align:middle;color:#0B2A14}
.p4-table tbody tr.p4-row-clickable{cursor:pointer;transition:background-color .12s}
.p4-table tbody tr.p4-row-clickable:hover{background:#F7FBF4}
.p4-table tbody tr.p4-row-expanded{background:#EEF6E9}
.p4-table tbody tr.p4-subrow td{background:#FAFCF8;padding:10px 14px 12px 26px;border-bottom:2px solid #DCE7D5}
.p4-num{text-align:right;font-variant-numeric:tabular-nums;font-family:"IBM Plex Mono",monospace}
.p4-center{text-align:center}
.p4-mono{font-family:"IBM Plex Mono",monospace;font-variant-numeric:tabular-nums}

/* Badges */
.p4-base-tag{display:inline-flex;align-items:center;padding:2px 7px;border-radius:6px;background:#F2F7EE;border:1px solid #DCE7D5;color:#004415;font-size:10.5px;font-weight:800;cursor:pointer;transition:all .12s;margin:1px 3px 1px 0}
.p4-base-tag:hover{background:#004415;color:#FEDC00;border-color:#004415}
.p4-term-tag{display:inline-flex;align-items:center;padding:1px 6px;border-radius:5px;background:#FFFAEB;border:1px solid #FEDF89;color:#B54708;font-size:9.5px;font-weight:800;margin-left:6px}
.p4-nc-badge{display:inline-flex;align-items:center;justify-content:center;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:800;background:#FEF3F2;color:#B42318;border:1px solid #FECDCA}
.p4-nc-badge--dark{background:#004415;color:#FEDC00;border-color:#004415}
.p4-pct-badge{display:inline-flex;align-items:center;justify-content:center;padding:2px 7px;border-radius:999px;font-size:10.5px;font-weight:800}
.p4-pct-badge--hi{background:#FEF3F2;color:#D92D20;border:1px solid #FECDCA}
.p4-pct-badge--md{background:#FFFAEB;color:#B54708;border:1px solid #FEDF89}
.p4-pct-badge--lo{background:#F2F7EE;color:#004415;border:1px solid #DCE7D5}
.p4-cell-zero{color:#B8C7BD;font-weight:600}
.p4-cell-cnt{display:inline-flex;align-items:center;justify-content:center;min-width:24px;padding:1px 6px;border-radius:6px;font-size:11px;font-weight:800;background:#EBF3E6;color:#004415}
.p4-cell-cnt--hi{background:#FEF3F2;color:#B42318;border:1px solid #FECDCA}

/* Item badges */
.p4-item-badges{display:flex;flex-wrap:wrap;gap:4px}
.p4-item-badge{display:inline-flex;align-items:center;padding:2px 7px;border-radius:6px;font-size:10px;font-weight:800;white-space:nowrap;border:1px solid transparent}
.p4-item-1{background:#FEF3F2;color:#B42318;border-color:#FECDCA}
.p4-item-2{background:#FFFAEB;color:#B54708;border-color:#FEDF89}
.p4-item-3{background:#EFF8FF;color:#175CD3;border-color:#B2DDFF}
.p4-item-4{background:#ECFDF3;color:#004415;border-color:#ABEFC6}
.p4-item-5{background:#FDF2FA;color:#9E1F63;border-color:#FCCEEE}

.p4-bloq-yes{display:inline-flex;padding:2px 7px;border-radius:999px;background:#D92D20;color:#fff;font-size:10px;font-weight:800}
.p4-bloq-no{display:inline-flex;padding:2px 7px;border-radius:999px;background:#F2F7EE;color:#55665A;border:1px solid #DCE7D5;font-size:10px;font-weight:700}
.p4-mod-tag{display:inline-flex;padding:1px 6px;border-radius:5px;background:#F2F7EE;color:#004415;border:1px solid #DCE7D5;font-size:10px;font-weight:800}
.p4-multi-tag{display:inline-flex;padding:1px 6px;border-radius:5px;background:#FEDC00;color:#0B2A14;font-size:9.5px;font-weight:800;margin-left:4px}

/* Grouped Por Blitz cards */
.p4-group-list{display:flex;flex-direction:column;gap:10px}
.p4-group-card{background:#fff;border:1px solid #DCE7D5;border-radius:14px;overflow:hidden;box-shadow:0 2px 8px #00441506}
.p4-group-hdr{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;padding:11px 14px;background:#F7FBF4;cursor:pointer;border-bottom:1px solid transparent;transition:background-color .15s}
.p4-group-hdr:hover{background:#EEF6E9}
.p4-group-hdr.is-open{border-bottom-color:#DCE7D5;background:#EEF6E9}
.p4-group-left{display:flex;align-items:center;gap:10px;min-width:0;flex-wrap:wrap}
.p4-caret{display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;border-radius:6px;background:#004415;color:#FEDC00;font-size:11px;font-weight:800;flex-shrink:0}
.p4-group-name{font-size:13px;font-weight:800;color:#0B2A14}
.p4-group-email{font-size:11px;font-weight:600;color:#55665A}
.p4-group-right{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.p4-empty{padding:36px 20px;text-align:center;color:#55665A;display:flex;flex-direction:column;align-items:center;gap:10px}
.p4-empty-title{font-size:14px;font-weight:800;color:#0B2A14}
.p4-detail-text{font-size:11px;color:#344639;line-height:1.35;max-width:260px}
.p4-detail-lbl{font-weight:800;color:#004415}
.p4-expand-ico{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;border-radius:5px;background:#F2F7EE;border:1px solid #DCE7D5;color:#004415;font-size:10px;font-weight:800;margin-right:6px;flex-shrink:0}
.p4-row-expanded .p4-expand-ico{background:#004415;color:#FEDC00;border-color:#004415}
.p4-subtable-title{font-size:11px;font-weight:800;color:#004415;text-transform:uppercase;letter-spacing:.03em;margin-bottom:8px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}
.p4-note-bar{display:flex;align-items:center;gap:8px;padding:7px 12px;border-radius:10px;background:#FFFAEB;border:1px solid #FEDF89;color:#93370D;font-size:11.5px;font-weight:600}
</style>"""

P4_COMPONENT_JS = r"""
const P4_ITEMS=[
  {id:1,key:"ITEM1",short:"EPI",label:"01 · EPIs",full:"Item 1 · EPIs",cls:"p4-item-1"},
  {id:2,key:"ITEM2",short:"Veíc.",label:"02 · Veículo",full:"Item 2 · Veículo",cls:"p4-item-2"},
  {id:3,key:"ITEM3",short:"Tanq.",label:"03 · Tanque",full:"Item 3 · Tanque",cls:"p4-item-3"},
  {id:4,key:"ITEM4",short:"Aterr.",label:"04 · Aterram.",full:"Item 4 · Aterramento",cls:"p4-item-4"},
  {id:5,key:"ITEM5",short:"Ch.G.",label:"05 · Ch. Geral",full:"Item 5 · Chave Geral",cls:"p4-item-5"}
];
const P4_ITEM_MAP=Object.fromEntries(P4_ITEMS.map(it=>[it.id,it]));
function p4FmtDate(iso){
  if(!iso||iso.length<10)return iso||"-";
  return `${iso.slice(8,10)}/${iso.slice(5,7)}/${iso.slice(0,4)}`;
}
function p4CsvCell(v){
  const s=String(v==null?"":v).replace(/\r?\n/g," ");
  return `"${s.replace(/"/g,'""')}"`;
}
function p4DetailParts(r){
  const parts=[];
  if(r.rawEpiNok)parts.push({lbl:"EPI",val:r.rawEpiNok});
  else if(r.rawFailedItems&&r.rawFailedItems.includes(1))parts.push({lbl:"EPI",val:"Não especificado"});
  if(r.rawPecaNok)parts.push({lbl:"Peça",val:r.rawPecaNok});
  else if(r.rawFailedItems&&r.rawFailedItems.includes(2))parts.push({lbl:"Peça",val:"Não especificada"});
  return parts;
}
function p4DetailString(r){
  const parts=p4DetailParts(r);
  return parts.length?parts.map(p=>`${p.lbl}: ${p.val}`).join(" | "):"-";
}

function OpsulPage4NC({recordsNoBaseFilter,recordsFiltered,selectedBase,onSelectBase,resetCounter,onLocalFilterChange}){
  const h=de.createElement;
  const[viewMode,setViewMode]=de.useState("POR_BASE");
  const[blitzLayout,setBlitzLayout]=de.useState("GROUPED");
  const[itemFilter,setItemFilter]=de.useState(0);
  const[selectedPerson,setSelectedPerson]=de.useState("ALL");
  const[searchQuery,setSearchQuery]=de.useState("");
  const[sortCol,setSortCol]=de.useState("blitzesNC");
  const[sortDir,setSortDir]=de.useState("desc");
  const[blitzSortCol,setBlitzSortCol]=de.useState("data");
  const[blitzSortDir,setBlitzSortDir]=de.useState("desc");
  const[expandedPeople,setExpandedPeople]=de.useState({});
  const[openGroups,setOpenGroups]=de.useState({});
  const[allGroupsExpanded,setAllGroupsExpanded]=de.useState(!1);

  de.useEffect(()=>{
    if(resetCounter>0){
      setItemFilter(0);
      setSelectedPerson("ALL");
      setSearchQuery("");
      setExpandedPeople({});
    }
  },[resetCounter]);

  const hasLocalFilter=itemFilter!==0||selectedPerson!=="ALL"||searchQuery.trim()!=="";
  de.useEffect(()=>{
    if(onLocalFilterChange)onLocalFilterChange(hasLocalFilter);
  },[hasLocalFilter,onLocalFilterChange]);

  const clearLocalFilters=()=>{
    setItemFilter(0);
    setSelectedPerson("ALL");
    setSearchQuery("");
  };

  // All NC records before Base filter (for Base quick pills)
  const ncNoBase=de.useMemo(()=>recordsNoBaseFilter.filter(r=>!r.allOk),[recordsNoBaseFilter]);

  // Base pills (sorted by NC count desc)
  const basePills=de.useMemo(()=>{
    const map=new Map();
    for(const r of ncNoBase){
      const cur=map.get(r.base)||{base:r.base,nc:0,itens:0};
      cur.nc+=1;
      cur.itens+=(r.rawFailedItems?r.rawFailedItems.length:1);
      map.set(r.base,cur);
    }
    return Array.from(map.values()).sort((a,b)=>b.nc-a.nc||a.base.localeCompare(b.base));
  },[ncNoBase]);

  // All NC records within the active Base + global filters
  const baseNC=de.useMemo(()=>recordsFiltered.filter(r=>!r.allOk),[recordsFiltered]);

  // Item counts on baseNC (filtered by person/search if set, or on baseNC for stable pills)
  const baseNCByPersonSearch=de.useMemo(()=>{
    const qNorm=F2(searchQuery);
    return baseNC.filter(r=>{
      if(selectedPerson!=="ALL"&&(r.responsavel||"N/I")!==selectedPerson)return !1;
      if(qNorm){
        const hay=F2(`${r.responsavel} ${r.rawResponsavel||""} ${r.placa} ${r.transportadora} ${r.rawTransportadora||""} ${r.base} ${r.id} ${r.rawEpiNok||""} ${r.rawPecaNok||""}`);
        if(!hay.includes(qNorm))return !1;
      }
      return !0;
    });
  },[baseNC,selectedPerson,searchQuery]);

  const itemPillCounts=de.useMemo(()=>{
    const cnt={0:baseNCByPersonSearch.length,1:0,2:0,3:0,4:0,5:0};
    for(const r of baseNCByPersonSearch){
      for(const it of(r.rawFailedItems||[]))cnt[it]=(cnt[it]||0)+1;
    }
    return cnt;
  },[baseNCByPersonSearch]);

  // Final filtered NC records
  const filteredNC=de.useMemo(()=>{
    if(itemFilter===0)return baseNCByPersonSearch;
    return baseNCByPersonSearch.filter(r=>(r.rawFailedItems||[]).includes(itemFilter));
  },[baseNCByPersonSearch,itemFilter]);

  // Dropdown list of people with NC in active Base (independent of selectedPerson so user can switch)
  const peopleOptions=de.useMemo(()=>{
    const map=new Map();
    for(const r of baseNC){
      if(itemFilter!==0&&!(r.rawFailedItems||[]).includes(itemFilter))continue;
      const nome=(r.responsavel||"N/I").trim()||"N/I";
      const cur=map.get(nome)||{nome,nc:0,isTerminal:!!r.isNonPersonTerminal||nome==="N/I"};
      cur.nc+=1;
      map.set(nome,cur);
    }
    return Array.from(map.values()).sort((a,b)=>b.nc-a.nc||a.nome.localeCompare(b.nome));
  },[baseNC,itemFilter]);

  // Map of total blitzes (OK + NC) per person in recordsFiltered
  const personTotalBlitzMap=de.useMemo(()=>{
    const map=new Map();
    for(const r of recordsFiltered){
      const nome=(r.responsavel||"N/I").trim()||"N/I";
      map.set(nome,(map.get(nome)||0)+1);
    }
    return map;
  },[recordsFiltered]);

  // Distinct totals in active Base + global filter
  const kpiStats=de.useMemo(()=>{
    const totalBlitzBase=recordsFiltered.length;
    const totalPersonsSet=new Set();
    for(const r of recordsFiltered){
      const nm=(r.responsavel||"N/I").trim()||"N/I";
      totalPersonsSet.add(nm);
    }
    const ncPersonsSet=new Set();
    const ncBasesSet=new Set();
    const itemTotals={1:0,2:0,3:0,4:0,5:0};
    let totalItensNC=0;
    let multiNcBlitzes=0;
    let terminalNcCount=0;
    for(const r of filteredNC){
      const nm=(r.responsavel||"N/I").trim()||"N/I";
      ncPersonsSet.add(nm);
      ncBasesSet.add(r.base);
      const items=r.rawFailedItems&&r.rawFailedItems.length?r.rawFailedItems:[];
      totalItensNC+=items.length;
      if(items.length>1)multiNcBlitzes+=1;
      if(r.isNonPersonTerminal||nm==="N/I")terminalNcCount+=1;
      for(const it of items)itemTotals[it]=(itemTotals[it]||0)+1;
    }
    let topItem=null;
    for(const def of P4_ITEMS){
      const c=itemTotals[def.id]||0;
      if(c>0&&(!topItem||c>topItem.count))topItem={...def,count:c};
    }
    const denomBlitz=selectedPerson!=="ALL"?(personTotalBlitzMap.get(selectedPerson)||totalBlitzBase):totalBlitzBase;
    const taxaNC=denomBlitz>0?(filteredNC.length/denomBlitz)*100:0;
    const totalBasesInScope=new Set(recordsFiltered.map(r=>r.base)).size;
    return{
      blitzesNC:filteredNC.length,
      denomBlitz,
      totalBlitzBase,
      taxaNC,
      pessoasNC:ncPersonsSet.size,
      totalPessoas:totalPersonsSet.size,
      basesNC:ncBasesSet.size,
      totalBasesInScope,
      totalItensNC,
      multiNcBlitzes,
      topItem,
      terminalNcCount
    };
  },[recordsFiltered,filteredNC,selectedPerson,personTotalBlitzMap]);

  // Consolidated rows by Person (Por Base mode)
  const personRows=de.useMemo(()=>{
    const map=new Map();
    for(const r of filteredNC){
      const nome=(r.responsavel||"N/I").trim()||"N/I";
      let row=map.get(nome);
      if(!row){
        row={
          nome,
          email:r.responsavelEmail||Jn[nome]||"",
          isTerminal:!!r.isNonPersonTerminal||nome==="N/I",
          basesMap:new Map(),
          totalBlitzes:personTotalBlitzMap.get(nome)||0,
          blitzesNC:0,
          i1:0,i2:0,i3:0,i4:0,i5:0,
          totalItensNC:0,
          multiNcCount:0,
          ultimaDataNC:"",
          blitzes:[]
        };
        map.set(nome,row);
      }
      if(!row.email&&r.responsavelEmail)row.email=r.responsavelEmail;
      row.basesMap.set(r.base,(row.basesMap.get(r.base)||0)+1);
      row.blitzesNC+=1;
      const items=r.rawFailedItems||[];
      if(items.includes(1))row.i1+=1;
      if(items.includes(2))row.i2+=1;
      if(items.includes(3))row.i3+=1;
      if(items.includes(4))row.i4+=1;
      if(items.includes(5))row.i5+=1;
      row.totalItensNC+=items.length;
      if(items.length>1)row.multiNcCount+=1;
      if(!row.ultimaDataNC||r.data>row.ultimaDataNC)row.ultimaDataNC=r.data;
      row.blitzes.push(r);
    }
    const arr=Array.from(map.values()).map(row=>{
      const bases=Array.from(row.basesMap.entries()).sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0])).map(([b])=>b);
      const totalB=Math.max(row.totalBlitzes,row.blitzesNC);
      const pctNC=totalB>0?(row.blitzesNC/totalB)*100:0;
      row.blitzes.sort((a,b)=>b.data.localeCompare(a.data)||a.id.localeCompare(b.id));
      return{...row,bases,totalBlitzes:totalB,pctNC};
    });
    const dir=sortDir==="asc"?1:-1;
    arr.sort((a,b)=>{
      if(sortCol==="nome")return dir*a.nome.localeCompare(b.nome,"pt-BR");
      if(sortCol==="pctNC")return dir*(a.pctNC-b.pctNC)||b.blitzesNC-a.blitzesNC;
      if(sortCol==="totalBlitzes")return dir*(a.totalBlitzes-b.totalBlitzes)||b.blitzesNC-a.blitzesNC;
      if(sortCol==="totalItensNC")return dir*(a.totalItensNC-b.totalItensNC)||b.blitzesNC-a.blitzesNC;
      return dir*(a.blitzesNC-b.blitzesNC)||b.totalItensNC-a.totalItensNC||a.nome.localeCompare(b.nome,"pt-BR");
    });
    return arr;
  },[filteredNC,personTotalBlitzMap,sortCol,sortDir]);

  // Top 12 for horizontal bar chart (always ranked by Blitzes NC desc, even if table sorted differently)
  const top12People=de.useMemo(()=>{
    return [...personRows]
      .sort((a,b)=>b.blitzesNC-a.blitzesNC||b.totalItensNC-a.totalItensNC||a.nome.localeCompare(b.nome,"pt-BR"))
      .slice(0,12);
  },[personRows]);

  // Resumo por Base (for when selectedBase === "ALL")
  const baseSummaryRows=de.useMemo(()=>{
    const totalByBase=new Map();
    for(const r of recordsFiltered)totalByBase.set(r.base,(totalByBase.get(r.base)||0)+1);
    const map=new Map();
    for(const r of filteredNC){
      let cur=map.get(r.base);
      if(!cur){
        cur={base:r.base,totalBlitz:totalByBase.get(r.base)||0,blitzesNC:0,pessoasSet:new Set(),itensNC:0,itemCounts:{1:0,2:0,3:0,4:0,5:0}};
        map.set(r.base,cur);
      }
      cur.blitzesNC+=1;
      cur.pessoasSet.add((r.responsavel||"N/I").trim()||"N/I");
      const items=r.rawFailedItems||[];
      cur.itensNC+=items.length;
      for(const it of items)cur.itemCounts[it]=(cur.itemCounts[it]||0)+1;
    }
    return Array.from(map.values()).map(b=>{
      let principal=null;
      for(const def of P4_ITEMS){
        const c=b.itemCounts[def.id]||0;
        if(c>0&&(!principal||c>principal.count))principal={...def,count:c};
      }
      const tot=Math.max(b.totalBlitz,b.blitzesNC);
      return{
        base:b.base,
        totalBlitz:tot,
        blitzesNC:b.blitzesNC,
        pctNC:tot>0?(b.blitzesNC/tot)*100:0,
        pessoasNC:b.pessoasSet.size,
        itensNC:b.itensNC,
        principal
      };
    }).sort((a,b)=>b.blitzesNC-a.blitzesNC||b.itensNC-a.itensNC||a.base.localeCompare(b.base));
  },[recordsFiltered,filteredNC]);

  // Flat sorted blitz list (Por Blitz -> Lista Corrida)
  const flatBlitzes=de.useMemo(()=>{
    const arr=[...filteredNC];
    const dir=blitzSortDir==="asc"?1:-1;
    arr.sort((a,b)=>{
      if(blitzSortCol==="base")return dir*a.base.localeCompare(b.base)||b.data.localeCompare(a.data);
      if(blitzSortCol==="responsavel")return dir*(a.responsavel||"").localeCompare(b.responsavel||"","pt-BR")||b.data.localeCompare(a.data);
      if(blitzSortCol==="itens")return dir*((a.rawFailedItems||[]).length-(b.rawFailedItems||[]).length)||b.data.localeCompare(a.data);
      return dir*a.data.localeCompare(b.data)||a.id.localeCompare(b.id);
    });
    return arr;
  },[filteredNC,blitzSortCol,blitzSortDir]);

  const handleSort=(col)=>{
    if(sortCol===col)setSortDir(d=>d==="desc"?"asc":"desc");
    else{setSortCol(col);setSortDir(col==="nome"?"asc":"desc");}
  };
  const handleBlitzSort=(col)=>{
    if(blitzSortCol===col)setBlitzSortDir(d=>d==="desc"?"asc":"desc");
    else{setBlitzSortCol(col);setBlitzSortDir(col==="data"||col==="itens"?"desc":"asc");}
  };
  const sortArrow=(activeCol,col,dir)=>activeCol===col?(dir==="desc"?" ▼":" ▲"):"";

  const handleBasePick=(base)=>{
    const next=selectedBase===base?"ALL":base;
    onSelectBase(next);
    if(next!=="ALL"&&selectedPerson!=="ALL"){
      const stillExists=ncNoBase.some(r=>r.base===next&&(r.responsavel||"N/I")===selectedPerson);
      if(!stillExists)setSelectedPerson("ALL");
    }
  };

  const jumpToPersonBlitzes=(nome,e)=>{
    if(e)e.stopPropagation();
    setSelectedPerson(nome);
    setViewMode("POR_BLITZ");
    setOpenGroups(prev=>({...prev,[nome]:!0}));
  };

  const toggleExpandPerson=(nome)=>{
    setExpandedPeople(prev=>({...prev,[nome]:!prev[nome]}));
  };

  const isGroupOpen=(nome,idx)=>{
    if(openGroups[nome]!==undefined)return openGroups[nome];
    if(allGroupsExpanded)return !0;
    if(selectedPerson!=="ALL"||personRows.length<=3)return !0;
    return idx<3;
  };
  const toggleGroup=(nome,idx)=>{
    const cur=isGroupOpen(nome,idx);
    setOpenGroups(prev=>({...prev,[nome]:!cur}));
  };
  const toggleAllGroups=()=>{
    const next=!allGroupsExpanded;
    setAllGroupsExpanded(next);
    const map={};
    for(const p of personRows)map[p.nome]=next;
    setOpenGroups(map);
  };

  // Dedicated Page 4 CSV export
  const exportP4Csv=()=>{
    const dateStamp=new Date().toISOString().slice(0,10);
    const baseTag=selectedBase==="ALL"?"TodasBases":selectedBase;
    let lines=[];
    let fname="";
    if(viewMode==="POR_BASE"){
      const header=["Ranking","Pessoa_Responsavel","Email","Tipo_Registro","Bases","Total_Blitzes","Blitzes_NC","Taxa_NC_Pct","Item1_EPIs","Item2_Veiculo","Item3_Tanque","Item4_Aterramento","Item5_ChaveGeral","Total_Itens_NC","Ultima_Blitz_NC"];
      lines=[header.join(";"),...personRows.map((p,i)=>[
        i+1,
        p4CsvCell(p.nome),
        p4CsvCell(p.email),
        p4CsvCell(p.isTerminal?"Terminal/Coletivo":"Pessoa"),
        p4CsvCell(p.bases.join(", ")),
        p.totalBlitzes,
        p.blitzesNC,
        p.pctNC.toFixed(1).replace(".",","),
        p.i1,p.i2,p.i3,p.i4,p.i5,
        p.totalItensNC,
        p.ultimaDataNC
      ].join(";"))];
      fname=`OPER_OPSUL_P4_NaoConformes_PorBase_${baseTag}_${dateStamp}.csv`;
    }else{
      const header=["ID","Data","Base","Categoria","Pessoa_Responsavel","Email","Placa","Transportadora","CIF_FOB","Qtd_Itens_NC","Itens_Nao_Conformes","Item1_EPIs","Item2_Veiculo","Item3_Tanque","Item4_Aterramento","Item5_ChaveGeral","Detalhe_EPI_NOK","Detalhe_Peca_NOK","Bloqueio"];
      lines=[header.join(";"),...flatBlitzes.map(r=>{
        const f=r.rawFailedItems||[];
        const labels=f.map(id=>P4_ITEM_MAP[id]?P4_ITEM_MAP[id].full:`Item ${id}`).join(" | ");
        return[
          p4CsvCell(r.id),
          r.data,
          p4CsvCell(r.base),
          p4CsvCell(r.categoria),
          p4CsvCell(r.responsavel||"N/I"),
          p4CsvCell(r.responsavelEmail||""),
          p4CsvCell(r.placa),
          p4CsvCell(r.transportadora),
          p4CsvCell(r.cifFob),
          f.length,
          p4CsvCell(labels),
          f.includes(1)?"NC":"OK",
          f.includes(2)?"NC":"OK",
          f.includes(3)?"NC":"OK",
          f.includes(4)?"NC":"OK",
          f.includes(5)?"NC":"OK",
          p4CsvCell(r.rawEpiNok||""),
          p4CsvCell(r.rawPecaNok||""),
          r.bloqueado?"SIM":"NAO"
        ].join(";");
      })];
      fname=`OPER_OPSUL_P4_NaoConformes_PorBlitz_${baseTag}_${dateStamp}.csv`;
    }
    const csv="\uFEFF"+lines.join("\r\n");
    const blob=new Blob([csv],{type:"text/csv;charset=utf-8;"});
    const url=URL.createObjectURL(blob);
    const a=document.createElement("a");
    a.href=url;a.download=fname;a.click();
    URL.revokeObjectURL(url);
  };

  const renderItemBadges=(failedItems)=>h("div",{className:"p4-item-badges"},
    (failedItems||[]).map(id=>{
      const def=P4_ITEM_MAP[id];
      return h("span",{key:id,className:`p4-item-badge ${def?def.cls:"p4-item-1"}`},def?def.label:`Item ${id}`);
    })
  );

  const renderDetailCell=(r)=>{
    const parts=p4DetailParts(r);
    if(!parts.length)return h("span",{className:"p4-cell-zero"},"—");
    return h("div",{className:"p4-detail-text"},parts.map((pt,idx)=>
      h("div",{key:idx},h("span",{className:"p4-detail-lbl"},`${pt.lbl}: `),pt.val)
    ));
  };

  const renderBlitzTable=(rows,opts={})=>h("div",{className:"p4-table-wrap"},
    h("table",{className:"p4-table"},
      h("thead",null,
        h("tr",null,
          h("th",{className:opts.sortable?"is-sortable":"",onClick:opts.sortable?()=>handleBlitzSort("data"):undefined},`Data${opts.sortable?sortArrow(blitzSortCol,"data",blitzSortDir):""}`),
          h("th",{className:opts.sortable?"is-sortable":"",onClick:opts.sortable?()=>handleBlitzSort("base"):undefined},`Base${opts.sortable?sortArrow(blitzSortCol,"base",blitzSortDir):""}`),
          !opts.hidePerson&&h("th",{className:opts.sortable?"is-sortable":"",onClick:opts.sortable?()=>handleBlitzSort("responsavel"):undefined},`Pessoa (Responsável)${opts.sortable?sortArrow(blitzSortCol,"responsavel",blitzSortDir):""}`),
          h("th",null,"Placa"),
          h("th",null,"Transportadora"),
          h("th",{className:"is-center"},"CIF/FOB"),
          h("th",{className:opts.sortable?"is-sortable":"",onClick:opts.sortable?()=>handleBlitzSort("itens"):undefined},`Itens Não Conformes${opts.sortable?sortArrow(blitzSortCol,"itens",blitzSortDir):""}`),
          h("th",null,"Detalhe EPI / Peça NOK"),
          h("th",{className:"is-center"},"Bloqueio"),
          h("th",null,"ID")
        )
      ),
      h("tbody",null,
        rows.map(r=>h("tr",{key:`${r.id}_${r.data}`},
          h("td",{className:"p4-mono",style:{whiteSpace:"nowrap",fontWeight:700}},p4FmtDate(r.data)),
          h("td",null,h("button",{type:"button",className:"p4-base-tag",onClick:()=>handleBasePick(r.base),title:"Filtrar por esta base"},r.base)),
          !opts.hidePerson&&h("td",{style:{fontWeight:700}},
            h("span",null,r.responsavel||"N/I"),
            (r.isNonPersonTerminal||r.responsavel==="N/I")&&h("span",{className:"p4-term-tag",title:"Registro atribuído a terminal/conta coletiva ou sem responsável individual"},"Terminal")
          ),
          h("td",{className:"p4-mono",style:{whiteSpace:"nowrap",fontWeight:700}},r.placa||"-"),
          h("td",{style:{maxWidth:"190px",overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"},title:r.transportadora},r.transportadora||"-"),
          h("td",{className:"p4-center"},h("span",{className:"p4-mod-tag"},r.cifFob||"N/I")),
          h("td",null,
            renderItemBadges(r.rawFailedItems),
            (r.rawFailedItems||[]).length>1&&h("span",{className:"p4-multi-tag",style:{marginTop:"3px",marginLeft:0}},`${r.rawFailedItems.length} itens NC`)
          ),
          h("td",null,renderDetailCell(r)),
          h("td",{className:"p4-center"},h("span",{className:r.bloqueado?"p4-bloq-yes":"p4-bloq-no"},r.bloqueado?"Sim":"Não")),
          h("td",{className:"p4-mono",style:{fontSize:"11px",color:"#55665A"}},r.id)
        ))
      )
    )
  );

  const maxBarNc=top12People.length?Math.max(...top12People.map(p=>p.blitzesNC),1):1;

  return h("div",{className:"p4-root"},
    // 1. KPI Strip (4 Bento Cards)
    h("section",{className:"p4-kpi-grid"},
      // KPI 1: Blitzes Não Conformes
      h("div",{className:"p4-kpi-card p4-kpi-card--crit"},
        h("div",{className:"p4-kpi-top"},
          h("span",{className:"p4-kpi-label"},"Blitzes Não Conformes"),
          h("span",{className:"p4-kpi-pill p4-kpi-pill--crit p4-mono"},`${kpiStats.taxaNC.toFixed(1).replace(".",",")}% NC`)
        ),
        h("div",{className:"p4-kpi-val-row"},
          h("span",{className:"p4-kpi-val p4-kpi-val--crit p4-mono"},kpiStats.blitzesNC.toLocaleString("pt-BR")),
          h("span",{className:"p4-kpi-sub p4-mono"},`de ${kpiStats.denomBlitz.toLocaleString("pt-BR")} blitz`)
        ),
        h("div",{className:"p4-kpi-foot"},
          h("span",null,selectedBase==="ALL"?"Recorte: Todas as Bases":`Recorte: Base ${selectedBase}`),
          kpiStats.multiNcBlitzes>0&&h("strong",{className:"p4-mono"},`${kpiStats.multiNcBlitzes} multi-NC`)
        )
      ),
      // KPI 2: Pessoas com Não Conformes
      h("div",{className:"p4-kpi-card p4-kpi-card--alto"},
        h("div",{className:"p4-kpi-top"},
          h("span",{className:"p4-kpi-label"},"Pessoas com Não Conformes"),
          h("span",{className:"p4-kpi-pill p4-kpi-pill--alto p4-mono"},kpiStats.totalPessoas>0?`${(kpiStats.pessoasNC/kpiStats.totalPessoas*100).toFixed(0)}% resp.`:"0%")
        ),
        h("div",{className:"p4-kpi-val-row"},
          h("span",{className:"p4-kpi-val p4-mono"},kpiStats.pessoasNC.toLocaleString("pt-BR")),
          h("span",{className:"p4-kpi-sub p4-mono"},`/ ${kpiStats.totalPessoas.toLocaleString("pt-BR")} responsáveis`)
        ),
        h("div",{className:"p4-kpi-foot"},
          h("span",null,personRows[0]?`Maior volume: ${personRows[0].nome.split(" ").slice(0,2).join(" ")}`:"Sem ocorrências"),
          personRows[0]&&h("strong",{className:"p4-mono"},`${personRows[0].blitzesNC} NC`)
        )
      ),
      // KPI 3: Bases com Não Conformes
      h("div",{className:"p4-kpi-card p4-kpi-card--vd"},
        h("div",{className:"p4-kpi-top"},
          h("span",{className:"p4-kpi-label"},"Bases com Não Conformes"),
          h("span",{className:"p4-kpi-pill p4-kpi-pill--vd p4-mono"},selectedBase==="ALL"?`${kpiStats.basesNC}/${kpiStats.totalBasesInScope}`:selectedBase)
        ),
        h("div",{className:"p4-kpi-val-row"},
          h("span",{className:"p4-kpi-val p4-mono"},kpiStats.basesNC.toLocaleString("pt-BR")),
          h("span",{className:"p4-kpi-sub"},kpiStats.basesNC===1?"base com desvio":"bases com desvios")
        ),
        h("div",{className:"p4-kpi-foot"},
          h("span",null,baseSummaryRows[0]?`Base líder: ${baseSummaryRows[0].base}`:"Nenhuma base c/ NC"),
          baseSummaryRows[0]&&h("strong",{className:"p4-mono"},`${baseSummaryRows[0].blitzesNC} NC (${baseSummaryRows[0].pctNC.toFixed(1).replace(".",",")}%)`)
        )
      ),
      // KPI 4: Total de Itens NC
      h("div",{className:"p4-kpi-card p4-kpi-card--vg"},
        h("div",{className:"p4-kpi-top"},
          h("span",{className:"p4-kpi-label"},"Total de Itens NC"),
          h("span",{className:"p4-kpi-pill p4-kpi-pill--soft p4-mono"},"5 itens reais")
        ),
        h("div",{className:"p4-kpi-val-row"},
          h("span",{className:"p4-kpi-val p4-mono"},kpiStats.totalItensNC.toLocaleString("pt-BR")),
          h("span",{className:"p4-kpi-sub p4-mono"},kpiStats.blitzesNC>0?`${(kpiStats.totalItensNC/kpiStats.blitzesNC).toFixed(2).replace(".",",")} itens/blitz`:"0 itens/blitz")
        ),
        h("div",{className:"p4-kpi-foot"},
          h("span",null,"Mais recorrente:"),
          kpiStats.topItem?h("strong",null,`${kpiStats.topItem.label} (${kpiStats.topItem.count})`):h("span",null,"—")
        )
      )
    ),

    // 2. Control Bar
    h("section",{className:"p4-ctrl-card"},
      h("div",{className:"p4-ctrl-row"},
        h("div",{className:"p4-ctrl-left"},
          h("div",{className:"p4-seg",role:"tablist","aria-label":"Modo de visualização de Não Conformes"},
            h("button",{type:"button",role:"tab","aria-selected":viewMode==="POR_BASE",className:`p4-seg-btn ${viewMode==="POR_BASE"?"is-active":""}`,onClick:()=>setViewMode("POR_BASE")},
              h(x1,{className:"w-3.5 h-3.5"}),
              "Por Base (Consolidado)"
            ),
            h("button",{type:"button",role:"tab","aria-selected":viewMode==="POR_BLITZ",className:`p4-seg-btn ${viewMode==="POR_BLITZ"?"is-active":""}`,onClick:()=>setViewMode("POR_BLITZ")},
              h(H1,{className:"w-3.5 h-3.5"}),
              "Por Blitz (Detalhado)"
            )
          ),
          selectedPerson!=="ALL"&&h("span",{className:"p4-active-chip"},
            h("span",null,`Pessoa: ${selectedPerson}`),
            h("button",{type:"button",onClick:()=>setSelectedPerson("ALL"),title:"Remover filtro de pessoa","aria-label":"Remover filtro de pessoa"},
              h(Rn,{className:"w-3 h-3"})
            )
          )
        ),
        h("div",{className:"p4-ctrl-right"},
          h("div",{className:"p4-search-wrap"},
            h(z1,{className:"p4-search-ico"}),
            h("input",{
              type:"text",
              value:searchQuery,
              onChange:e=>setSearchQuery(e.target.value),
              placeholder:"Buscar pessoa, placa ou transp...",
              "aria-label":"Buscar pessoa, placa ou transportadora",
              className:"p4-search-input"
            }),
            searchQuery&&h("button",{type:"button",className:"p4-search-clear",onClick:()=>setSearchQuery(""),title:"Limpar busca"},
              h(Rn,{className:"w-3 h-3"})
            )
          ),
          h("select",{
            value:selectedPerson,
            onChange:e=>setSelectedPerson(e.target.value),
            "aria-label":"Filtrar por Pessoa",
            className:"p4-select"
          },
            h("option",{value:"ALL"},`Pessoa: Todas (${peopleOptions.length} c/ NC)`),
            peopleOptions.map(p=>h("option",{key:p.nome,value:p.nome},`${p.nome}${p.isTerminal?" [Terminal]":""} (${p.nc} NC)`))
          ),
          hasLocalFilter&&h("button",{type:"button",className:"p4-btn p4-btn--warn",onClick:clearLocalFilters},
            h(Rn,{className:"w-3.5 h-3.5"}),
            "Limpar Pág. 4"
          ),
          h("button",{type:"button",className:"p4-btn p4-btn--primary",onClick:exportP4Csv,title:`Exportar visão ${viewMode==="POR_BASE"?"Por Base":"Por Blitz"} em CSV`},
            h(pu,{className:"w-3.5 h-3.5"}),
            `Exportar CSV (${viewMode==="POR_BASE"?"Por Base":"Por Blitz"})`
          )
        )
      ),

      // Quick filter strip: Base pills
      h("div",{className:"p4-strip"},
        h("span",{className:"p4-strip-label"},h(x1,{className:"w-3 h-3"}),"Base:"),
        h("button",{type:"button",className:`p4-pill ${selectedBase==="ALL"?"is-active":""}`,onClick:()=>onSelectBase("ALL")},
          "Todas",
          h("span",{className:"p4-pill-cnt p4-mono"},`${ncNoBase.length} NC`)
        ),
        basePills.map(bp=>h("button",{
          key:bp.base,
          type:"button",
          className:`p4-pill ${selectedBase===bp.base?"is-active":""}`,
          onClick:()=>handleBasePick(bp.base)
        },
          bp.base,
          h("span",{className:"p4-pill-cnt p4-pill-cnt--crit p4-mono"},bp.nc)
        )),
        selectedBase!=="ALL"&&!basePills.some(b=>b.base===selectedBase)&&h("button",{
          type:"button",
          className:"p4-pill is-active",
          onClick:()=>onSelectBase("ALL")
        },
          selectedBase,
          h("span",{className:"p4-pill-cnt p4-mono"},"0 NC")
        )
      ),

      // Quick filter strip: Item NC pills
      h("div",{className:"p4-strip"},
        h("span",{className:"p4-strip-label"},h(H1,{className:"w-3 h-3"}),"Item NC:"),
        h("button",{type:"button",className:`p4-pill ${itemFilter===0?"is-active":""}`,onClick:()=>setItemFilter(0)},
          "Todos",
          h("span",{className:"p4-pill-cnt p4-mono"},itemPillCounts[0])
        ),
        P4_ITEMS.map(it=>h("button",{
          key:it.id,
          type:"button",
          className:`p4-pill ${itemFilter===it.id?"is-active":""}`,
          onClick:()=>setItemFilter(itemFilter===it.id?0:it.id)
        },
          it.full,
          h("span",{className:"p4-pill-cnt p4-mono"},itemPillCounts[it.id]||0)
        ))
      )
    ),

    // Terminal / collective notice if present in filtered results
    kpiStats.terminalNcCount>0&&h("div",{className:"p4-note-bar"},
      h(H1,{className:"w-3.5 h-3.5",style:{flexShrink:0}}),
      h("span",null,`Nota: ${kpiStats.terminalNcCount} blitz${kpiStats.terminalNcCount>1?"es":""} não conforme${kpiStats.terminalNcCount>1?"s":""} no recorte está marcada como conta/terminal coletivo (ex.: Agente Argos) e foi mantida visível com etiqueta "Terminal" para evitar qualquer omissão de desvios.`)
    ),

    // Empty state
    filteredNC.length===0?h("section",{className:"p4-card"},
      h("div",{className:"p4-empty"},
        h(On,{style:{width:"32px",height:"32px",color:"#268200"}}),
        h("div",{className:"p4-empty-title"},"Nenhuma blitz não conforme encontrada neste recorte"),
        h("div",{className:"p4-card-sub"},selectedBase!=="ALL"?`A base ${selectedBase} não possui não conformidades para os filtros aplicados.`:"Ajuste os filtros de período, base, pessoa ou item não conforme."),
        h("div",{style:{display:"flex",gap:"8px",flexWrap:"wrap",justifyContent:"center",marginTop:"4px"}},
          hasLocalFilter&&h("button",{type:"button",className:"p4-btn p4-btn--warn",onClick:clearLocalFilters},"Limpar filtros da Pág. 4"),
          selectedBase!=="ALL"&&h("button",{type:"button",className:"p4-btn p4-btn--primary",onClick:()=>onSelectBase("ALL")},"Ver todas as bases")
        )
      )
    ):

    // =========================================================================
    // MODE 1: POR BASE (Consolidado por Pessoa & Base)
    // =========================================================================
    viewMode==="POR_BASE"?h(de.Fragment,null,
      // Top section: Horizontal Bar Chart (+ Resumo por Base when ALL bases selected)
      h("section",{className:selectedBase==="ALL"?"p4-two-col":""},
        // Horizontal bar chart: Top 12 Pessoas com Não Conformes
        h("div",{className:"p4-card"},
          h("div",{className:"p4-card-hdr"},
            h("div",{className:"p4-card-title-wrap"},
              h(fn,{className:"w-4 h-4",style:{color:"#004415"}}),
              h("h2",{className:"p4-card-title"},`Top ${top12People.length} Pessoas com Não Conformes${selectedBase!=="ALL"?` · ${selectedBase}`:""}`),
              h("span",{className:"p4-card-sub"},"(Clique na barra para filtrar)")
            ),
            h("span",{className:"p4-kpi-pill p4-kpi-pill--vd p4-mono"},`${personRows.length} pessoas`)
          ),
          h("div",{className:"p4-bars"},
            top12People.map((p,idx)=>{
              const widthPct=Math.max(6,Math.round((p.blitzesNC/maxBarNc)*100));
              const isSel=selectedPerson===p.nome;
              return h("div",{
                key:p.nome,
                className:`p4-bar-row ${idx===0?"is-top":""} ${isSel?"is-selected":""}`,
                onClick:()=>setSelectedPerson(isSel?"ALL":p.nome),
                title:`${p.nome} · ${p.blitzesNC} blitzes NC (${p.pctNC.toFixed(1)}%) · ${p.totalItensNC} itens NC — Clique para filtrar`
              },
                h("span",{className:"p4-bar-rank p4-mono"},`#${idx+1}`),
                h("div",{className:"p4-bar-person"},
                  h("span",{className:"p4-bar-name"},p.nome),
                  h("span",{className:"p4-bar-meta p4-mono"},`${p.bases.join(", ")} · ${p.totalItensNC} itens`)
                ),
                h("div",{className:"p4-bar-track"},
                  h("div",{className:"p4-bar-fill",style:{width:`${widthPct}%`}})
                ),
                h("div",{className:"p4-bar-nums p4-mono"},
                  h("span",{className:"p4-bar-nc"},`${p.blitzesNC} NC`),
                  h("span",{className:"p4-bar-pct"},`${p.pctNC.toFixed(1).replace(".",",")}%`)
                )
              );
            })
          )
        ),

        // Compact Resumo por Base (only when Todas as Bases is selected)
        selectedBase==="ALL"&&h("div",{className:"p4-card"},
          h("div",{className:"p4-card-hdr"},
            h("div",{className:"p4-card-title-wrap"},
              h(x1,{className:"w-4 h-4",style:{color:"#004415"}}),
              h("h2",{className:"p4-card-title"},"Resumo por Base"),
              h("span",{className:"p4-card-sub"},"(Clique na base para filtrar)")
            ),
            h("span",{className:"p4-kpi-pill p4-kpi-pill--soft p4-mono"},`${baseSummaryRows.length} bases`)
          ),
          h("div",{className:"p4-table-wrap p4-table-wrap--compact"},
            h("table",{className:"p4-table"},
              h("thead",null,
                h("tr",null,
                  h("th",null,"Base"),
                  h("th",{className:"is-num"},"Blitzes"),
                  h("th",{className:"is-num"},"NC"),
                  h("th",{className:"is-num"},"% NC"),
                  h("th",{className:"is-num"},"Pessoas"),
                  h("th",null,"Principal Item NC")
                )
              ),
              h("tbody",null,
                baseSummaryRows.map(b=>h("tr",{
                  key:b.base,
                  className:"p4-row-clickable",
                  onClick:()=>handleBasePick(b.base),
                  title:`Clique para filtrar pela base ${b.base}`
                },
                  h("td",null,h("span",{className:"p4-base-tag"},b.base)),
                  h("td",{className:"p4-num"},b.totalBlitz.toLocaleString("pt-BR")),
                  h("td",{className:"p4-num"},h("span",{className:"p4-nc-badge"},b.blitzesNC)),
                  h("td",{className:"p4-num"},h("span",{className:`p4-pct-badge ${b.pctNC>=20?"p4-pct-badge--hi":b.pctNC>=10?"p4-pct-badge--md":"p4-pct-badge--lo"}`},`${b.pctNC.toFixed(1).replace(".",",")}%`)),
                  h("td",{className:"p4-num",style:{fontWeight:700}},b.pessoasNC),
                  h("td",null,b.principal?h("span",{className:`p4-item-badge ${b.principal.cls}`},`${b.principal.label} (${b.principal.count})`):"—")
                ))
              )
            )
          )
        )
      ),

      // Main Table: Não Conformes por Pessoa (filtrado por Base)
      h("section",{className:"p4-card"},
        h("div",{className:"p4-card-hdr"},
          h("div",{className:"p4-card-title-wrap"},
            h(_1,{className:"w-4 h-4",style:{color:"#004415"}}),
            h("h2",{className:"p4-card-title"},`Não Conformes por Pessoa${selectedBase!=="ALL"?` · Base ${selectedBase}`:" · Todas as Bases"}`),
            h("span",{className:"p4-card-sub"},"(Clique na linha para expandir as blitzes NC ou use \"Ver Blitzes\")")
          ),
          h("div",{style:{display:"flex",alignItems:"center",gap:"8px",flexWrap:"wrap"}},
            h("span",{className:"p4-kpi-pill p4-kpi-pill--soft p4-mono"},`${personRows.length} pessoas · ${kpiStats.blitzesNC} blitzes NC · ${kpiStats.totalItensNC} itens NC`)
          )
        ),
        h("div",{className:"p4-table-wrap"},
          h("table",{className:"p4-table"},
            h("thead",null,
              h("tr",null,
                h("th",{className:"is-num",style:{width:"36px"}},"#"),
                h("th",{className:"is-sortable",onClick:()=>handleSort("nome")},`Pessoa (Responsável)${sortArrow(sortCol,"nome",sortDir)}`),
                h("th",null,"Base(s)"),
                h("th",{className:"is-num is-sortable",onClick:()=>handleSort("totalBlitzes")},`Total Blitzes${sortArrow(sortCol,"totalBlitzes",sortDir)}`),
                h("th",{className:"is-num is-sortable",onClick:()=>handleSort("blitzesNC")},`Blitzes NC${sortArrow(sortCol,"blitzesNC",sortDir)}`),
                h("th",{className:"is-num is-sortable",onClick:()=>handleSort("pctNC")},`% NC${sortArrow(sortCol,"pctNC",sortDir)}`),
                h("th",{className:`is-center ${itemFilter===1?"is-col-hi":""}`,title:"Item 1 · EPIs"},"EPI"),
                h("th",{className:`is-center ${itemFilter===2?"is-col-hi":""}`,title:"Item 2 · Condições do Veículo"},"Veíc."),
                h("th",{className:`is-center ${itemFilter===3?"is-col-hi":""}`,title:"Item 3 · Condições do Tanque"},"Tanq."),
                h("th",{className:`is-center ${itemFilter===4?"is-col-hi":""}`,title:"Item 4 · Cabo de Aterramento"},"Aterr."),
                h("th",{className:`is-center ${itemFilter===5?"is-col-hi":""}`,title:"Item 5 · Chave Geral"},"Ch.G."),
                h("th",{className:"is-num is-sortable",onClick:()=>handleSort("totalItensNC")},`Itens NC${sortArrow(sortCol,"totalItensNC",sortDir)}`),
                h("th",{className:"is-center"},"Ação")
              )
            ),
            h("tbody",null,
              personRows.map((p,idx)=>{
                const isExp=!!expandedPeople[p.nome];
                const renderItemCell=(val,itemId)=>h("td",{className:"p4-center p4-mono"},
                  val>0?h("span",{className:`p4-cell-cnt ${itemFilter===itemId?"p4-cell-cnt--hi":""}`},val):h("span",{className:"p4-cell-zero"},"0")
                );
                return h(de.Fragment,{key:p.nome},
                  h("tr",{
                    className:`p4-row-clickable ${isExp?"p4-row-expanded":""}`,
                    onClick:()=>toggleExpandPerson(p.nome)
                  },
                    h("td",{className:"p4-num",style:{color:"#55665A",fontWeight:700}},idx+1),
                    h("td",null,
                      h("div",{style:{display:"flex",alignItems:"center"}},
                        h("span",{className:"p4-expand-ico"},isExp?"−":"+"),
                        h("div",null,
                          h("div",{style:{fontWeight:800,color:"#0B2A14"}},
                            p.nome,
                            p.isTerminal&&h("span",{className:"p4-term-tag"},"Terminal"),
                            p.multiNcCount>0&&h("span",{className:"p4-multi-tag",title:`${p.multiNcCount} blitz(es) com múltiplos itens NC`},`${p.multiNcCount} multi`)
                          ),
                          p.email&&h("div",{style:{fontSize:"10.5px",color:"#55665A"}},p.email)
                        )
                      )
                    ),
                    h("td",null,
                      p.bases.map(b=>h("button",{
                        key:b,
                        type:"button",
                        className:"p4-base-tag",
                        onClick:e=>{e.stopPropagation();handleBasePick(b);},
                        title:`Filtrar base ${b}`
                      },b))
                    ),
                    h("td",{className:"p4-num",style:{fontWeight:700,color:"#55665A"}},p.totalBlitzes.toLocaleString("pt-BR")),
                    h("td",{className:"p4-num"},h("span",{className:"p4-nc-badge"},p.blitzesNC)),
                    h("td",{className:"p4-num"},
                      h("span",{className:`p4-pct-badge ${p.pctNC>=25?"p4-pct-badge--hi":p.pctNC>=12?"p4-pct-badge--md":"p4-pct-badge--lo"}`},`${p.pctNC.toFixed(1).replace(".",",")}%`)
                    ),
                    renderItemCell(p.i1,1),
                    renderItemCell(p.i2,2),
                    renderItemCell(p.i3,3),
                    renderItemCell(p.i4,4),
                    renderItemCell(p.i5,5),
                    h("td",{className:"p4-num"},h("span",{className:"p4-nc-badge p4-nc-badge--dark"},p.totalItensNC)),
                    h("td",{className:"p4-center"},
                      h("button",{type:"button",className:"p4-btn p4-btn--xs",onClick:e=>jumpToPersonBlitzes(p.nome,e)},"Ver Blitzes")
                    )
                  ),
                  isExp&&h("tr",{className:"p4-subrow"},
                    h("td",{colSpan:13},
                      h("div",{className:"p4-subtable-title"},
                        h("span",null,`Blitzes Não Conformes de ${p.nome} (${p.blitzes.length} registros · ${p.totalItensNC} itens NC)`),
                        h("button",{type:"button",className:"p4-btn p4-btn--xs p4-btn--primary",onClick:e=>jumpToPersonBlitzes(p.nome,e)},"Abrir no modo Por Blitz →")
                      ),
                      renderBlitzTable(p.blitzes,{hidePerson:!0,sortable:!1})
                    )
                  )
                );
              })
            )
          )
        )
      )
    ):

    // =========================================================================
    // MODE 2: POR BLITZ (Detalhado por Blitz Não Conforme)
    // =========================================================================
    h("section",{className:"p4-card"},
      h("div",{className:"p4-card-hdr"},
        h("div",{className:"p4-card-title-wrap"},
          h(H1,{className:"w-4 h-4",style:{color:"#D92D20"}}),
          h("h2",{className:"p4-card-title"},`Blitzes Não Conformes — Detalhamento${selectedBase!=="ALL"?` · Base ${selectedBase}`:""}`),
          h("span",{className:"p4-kpi-pill p4-kpi-pill--crit p4-mono"},`${filteredNC.length} blitzes · ${kpiStats.totalItensNC} itens NC`)
        ),
        h("div",{style:{display:"flex",alignItems:"center",gap:"8px",flexWrap:"wrap"}},
          blitzLayout==="GROUPED"&&personRows.length>1&&h("button",{type:"button",className:"p4-btn p4-btn--xs",onClick:toggleAllGroups},
            allGroupsExpanded?"Recolher todos":"Expandir todos"
          ),
          h("div",{className:"p4-seg p4-seg-sm"},
            h("button",{type:"button",className:`p4-seg-btn ${blitzLayout==="GROUPED"?"is-active":""}`,onClick:()=>setBlitzLayout("GROUPED")},"Agrupado por Pessoa"),
            h("button",{type:"button",className:`p4-seg-btn ${blitzLayout==="FLAT"?"is-active":""}`,onClick:()=>setBlitzLayout("FLAT")},"Lista Corrida")
          )
        )
      ),
      blitzLayout==="GROUPED"?h("div",{className:"p4-group-list"},
        personRows.map((p,idx)=>{
          const open=isGroupOpen(p.nome,idx);
          return h("div",{key:p.nome,className:"p4-group-card"},
            h("div",{className:`p4-group-hdr ${open?"is-open":""}`,onClick:()=>toggleGroup(p.nome,idx)},
              h("div",{className:"p4-group-left"},
                h("span",{className:"p4-caret"},open?"▾":"▸"),
                h("div",null,
                  h("div",{className:"p4-group-name"},
                    p.nome,
                    p.isTerminal&&h("span",{className:"p4-term-tag"},"Terminal")
                  ),
                  p.email&&h("div",{className:"p4-group-email"},p.email)
                ),
                h("div",null,p.bases.map(b=>h("button",{
                  key:b,
                  type:"button",
                  className:"p4-base-tag",
                  onClick:e=>{e.stopPropagation();handleBasePick(b);}
                },b)))
              ),
              h("div",{className:"p4-group-right p4-mono"},
                h("span",{className:"p4-nc-badge"},`${p.blitzesNC} blitz${p.blitzesNC>1?"es":""} NC`),
                h("span",{className:"p4-nc-badge p4-nc-badge--dark"},`${p.totalItensNC} ite${p.totalItensNC>1?"ns":"m"} NC`),
                h("span",{className:`p4-pct-badge ${p.pctNC>=25?"p4-pct-badge--hi":p.pctNC>=12?"p4-pct-badge--md":"p4-pct-badge--lo"}`},`${p.pctNC.toFixed(1).replace(".",",")}% de ${p.totalBlitzes}`)
              )
            ),
            open&&h("div",{style:{padding:"10px 12px"}},
              renderBlitzTable(p.blitzes,{hidePerson:!0,sortable:!1})
            )
          );
        })
      ):renderBlitzTable(flatBlitzes,{hidePerson:!1,sortable:!0})
    )
  );
}
"""


def replace_exact_once(html: str, target: str, replacement: str, label: str) -> str:
    count = html.count(target)
    if count != 1:
        raise RuntimeError(
            f"Patch anchor '{label}' expected count=1, found count={count}."
        )
    return html.replace(target, replacement, 1)


def extract_module_script(html: str) -> str:
    m = re.search(r'<script type="module">(.*?)</script>', html, flags=re.S)
    if not m:
        raise RuntimeError("Could not locate <script type=\"module\"> block.")
    return m.group(1)


def verify_js_with_node(js_code: str) -> None:
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js not found in PATH; cannot syntax-check JS.")
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".mjs", encoding="utf-8", delete=False
    ) as tf:
        tf.write(js_code)
        tmp_path = Path(tf.name)
    try:
        res = subprocess.run(
            [node, "--check", str(tmp_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(
                f"node --check failed (exit {res.returncode}):\n{res.stderr}\n{res.stdout}"
            )
    finally:
        tmp_path.unlink(missing_ok=True)


def build_v3(input_path: Path, output_path: Path, skip_node_check: bool = False) -> None:
    if not input_path.is_file():
        raise FileNotFoundError(f"Input v2 HTML not found: {input_path}")

    html = input_path.read_text(encoding="utf-8")
    original_len = len(html)

    # 1. Update <title>
    html = replace_exact_once(
        html,
        "<title>OPER_OPSUL · Painel Regional de KPIs Blitz de SMS — Vibra Energia</title>",
        "<title>OPER_OPSUL - Painel Regional Blitz de SMS v3</title>",
        "html_title",
    )

    # 2. Inject scoped CSS for Page 4 right before </head>
    html = replace_exact_once(
        html,
        "</head>",
        f"{P4_STYLES}\n  </head>",
        "head_styles_inject",
    )

    # 3. Preserve raw multi-item NC fields in YN() (embedded Wu bitmask5)
    old_yn = (
        'function YN(d,A){return d.map(s=>{const[c,S,I,O,D,C,E,F,x,H,Q]=s,'
        'K=W1((F&1)!==0,(F&2)!==0,(F&4)!==0,(F&8)!==0,(F&16)!==0,H||"",Q||""),'
        'Se=(I||"N/I").toUpperCase(),oe=Se.slice(0,2),Ie=(O||"N/I").trim(),'
        'Be=Pn(Ie,Se),ze=(D||"").trim(),Ye=k1(ze);return{id:c,data:S||"2026-01-01",'
        'mes:(S||"2026-01").slice(0,7),base:Se,categoria:A.get(Se)||(["BA","AI","AR","RA","BE"].includes(oe)?oe:"BA"),'
        'responsavel:Be.nome,rawResponsavel:Ie,responsavelEmail:Be.email,transportadora:Ye,'
        'rawTransportadora:ze||"Não Informada",placa:C||"-",cifFob:E==="CIF"?"CIF":E==="FOB"?"FOB":"N/I",'
        'item1EpiOk:K.i1,item2VeiculoOk:K.i2,item3TanqueOk:K.i3,item4AterramentoOk:K.i4,item5ChaveGeralOk:K.i5,'
        'allOk:K.allOk,desviosCount:K.desviosCount,bloqueado:x===1,epiNok:K.epiNok,pecaNok:K.pecaNok}})}'
    )
    new_yn = (
        'function YN(d,A){return d.map(s=>{const[c,S,I,O,D,C,E,F,x,H,Q]=s,'
        'K=W1((F&1)!==0,(F&2)!==0,(F&4)!==0,(F&8)!==0,(F&16)!==0,H||"",Q||""),'
        'rf=[];(F&1)===0&&rf.push(1),(F&2)===0&&rf.push(2),(F&4)===0&&rf.push(3),(F&8)===0&&rf.push(4),(F&16)===0&&rf.push(5);'
        'const Se=(I||"N/I").toUpperCase(),oe=Se.slice(0,2),Ie=(O||"N/I").trim(),'
        'Be=Pn(Ie,Se),ze=(D||"").trim(),Ye=k1(ze);return{id:c,data:S||"2026-01-01",'
        'mes:(S||"2026-01").slice(0,7),base:Se,categoria:A.get(Se)||(["BA","AI","AR","RA","BE"].includes(oe)?oe:"BA"),'
        'responsavel:Be.nome,rawResponsavel:Ie,responsavelEmail:Be.email,isNonPersonTerminal:!!Be.isNonPersonTerminal,'
        'transportadora:Ye,rawTransportadora:ze||"Não Informada",placa:C||"-",cifFob:E==="CIF"?"CIF":E==="FOB"?"FOB":"N/I",'
        'item1EpiOk:K.i1,item2VeiculoOk:K.i2,item3TanqueOk:K.i3,item4AterramentoOk:K.i4,item5ChaveGeralOk:K.i5,'
        'allOk:K.allOk,desviosCount:K.desviosCount,bloqueado:x===1,epiNok:K.epiNok,pecaNok:K.pecaNok,'
        'rawFailedItems:rf,rawEpiNok:(H||"").trim(),rawPecaNok:(Q||"").trim()}})}'
    )
    html = replace_exact_once(html, old_yn, new_yn, "YN_raw_failed_items")

    # 4. Inject OpsulPage4NC component right before function ZN()
    html = replace_exact_once(
        html,
        'function ZN(){const[d,A]=de.useState("PAGE1"),',
        f"{P4_COMPONENT_JS}\n"
        'function ZN(){const[d,A]=de.useState("PAGE1"),[p4Reset,setP4Reset]=de.useState(0),[p4LocalActive,setP4LocalActive]=de.useState(!1),',
        "ZN_inject_page4_component_and_state",
    )

    # 5. Preserve raw multi-item NC fields in V2() (live Dataverse/API mapping)
    old_v2_map = (
        'const he=qe.value.data.map(Fe=>{const G=W1(Fe.opsul_item01_epis_ok!==!1,Fe.opsul_item02_veiculo_ok!==!1,'
        'Fe.opsul_item03_tanque_ok!==!1,Fe.opsul_item04_aterramento_ok!==!1,Fe.opsul_item05_chave_geral_ok!==!1,'
        '(Fe.opsul_qual_epi_inapropriado||"").trim(),(Fe.opsul_qual_peca_nao_conforme||"").trim()),'
        'Da=(Fe.opsul_base||"N/I").trim().toUpperCase(),Ha=(Fe.opsul_cif_fob||"N/I").trim().toUpperCase(),'
        '_e=(Fe.opsul_responsavel_nome||Fe.opsul_sp_author||"N/I").trim(),b=(Fe.opsul_responsavel_email||"").trim(),'
        '_=Pn(_e,Da,b),fe=(Fe.opsul_transportadora||"").trim(),Ca=k1(fe);return{id:(Fe.opsul_blitzsmsid||"").slice(0,8),'
        'data:(Fe.opsul_data||"2026-11-05").slice(0,10),mes:(Fe.opsul_data||"2026-11").slice(0,7),base:Da,'
        'categoria:U0.get(Da)||Da.slice(0,2)||"BA",responsavel:_.nome,rawResponsavel:_e,responsavelEmail:_.email,'
        'transportadora:Ca,rawTransportadora:fe||"Não Informada",placa:(Fe.opsul_placa_ct||"-").trim(),'
        'cifFob:Ha==="CIF"?"CIF":Ha==="FOB"?"FOB":"N/I",item1EpiOk:G.i1,item2VeiculoOk:G.i2,item3TanqueOk:G.i3,'
        'item4AterramentoOk:G.i4,item5ChaveGeralOk:G.i5,allOk:G.allOk,desviosCount:G.desviosCount,'
        'bloqueado:(Fe.opsul_motorista_bloqueado||"").trim().toUpperCase()==="SIM",epiNok:G.epiNok,pecaNok:G.pecaNok}});'
    )
    new_v2_map = (
        'const he=qe.value.data.map(Fe=>{const G=W1(Fe.opsul_item01_epis_ok!==!1,Fe.opsul_item02_veiculo_ok!==!1,'
        'Fe.opsul_item03_tanque_ok!==!1,Fe.opsul_item04_aterramento_ok!==!1,Fe.opsul_item05_chave_geral_ok!==!1,'
        '(Fe.opsul_qual_epi_inapropriado||"").trim(),(Fe.opsul_qual_peca_nao_conforme||"").trim()),'
        'rf=[];Fe.opsul_item01_epis_ok===!1&&rf.push(1),Fe.opsul_item02_veiculo_ok===!1&&rf.push(2),'
        'Fe.opsul_item03_tanque_ok===!1&&rf.push(3),Fe.opsul_item04_aterramento_ok===!1&&rf.push(4),'
        'Fe.opsul_item05_chave_geral_ok===!1&&rf.push(5);'
        'const Da=(Fe.opsul_base||"N/I").trim().toUpperCase(),Ha=(Fe.opsul_cif_fob||"N/I").trim().toUpperCase(),'
        '_e=(Fe.opsul_responsavel_nome||Fe.opsul_sp_author||"N/I").trim(),b=(Fe.opsul_responsavel_email||"").trim(),'
        '_=Pn(_e,Da,b),fe=(Fe.opsul_transportadora||"").trim(),Ca=k1(fe);return{id:(Fe.opsul_blitzsmsid||"").slice(0,8),'
        'data:(Fe.opsul_data||"2026-11-05").slice(0,10),mes:(Fe.opsul_data||"2026-11").slice(0,7),base:Da,'
        'categoria:U0.get(Da)||Da.slice(0,2)||"BA",responsavel:_.nome,rawResponsavel:_e,responsavelEmail:_.email,'
        'isNonPersonTerminal:!!_.isNonPersonTerminal,transportadora:Ca,rawTransportadora:fe||"Não Informada",'
        'placa:(Fe.opsul_placa_ct||"-").trim(),cifFob:Ha==="CIF"?"CIF":Ha==="FOB"?"FOB":"N/I",'
        'item1EpiOk:G.i1,item2VeiculoOk:G.i2,item3TanqueOk:G.i3,item4AterramentoOk:G.i4,item5ChaveGeralOk:G.i5,'
        'allOk:G.allOk,desviosCount:G.desviosCount,bloqueado:(Fe.opsul_motorista_bloqueado||"").trim().toUpperCase()==="SIM",'
        'epiNok:G.epiNok,pecaNok:G.pecaNok,rawFailedItems:rf,'
        'rawEpiNok:(Fe.opsul_qual_epi_inapropriado||"").trim(),rawPecaNok:(Fe.opsul_qual_peca_nao_conforme||"").trim()}});'
    )
    html = replace_exact_once(html, old_v2_map, new_v2_map, "V2_live_raw_failed_items")

    # 6. Wire global "Limpar" button (ya / v0) to also clear Page 4 local filters
    old_clear = (
        'ya=oe!=="ALL"||Be!=="ALL"||Ye!=="ALL"||ae!=="ALL"||ra!=="ALL"||ea!=="ALL"||He!=="ALL"||aa!=="ALL"||Le!=="ALL"||P.trim()!=="",'
        'v0=()=>{Ie("ALL"),ze("ALL"),Ue("ALL"),le("ALL"),l0("ALL"),Ea("ALL"),za("ALL"),Oa("ALL"),w(""),ge(!1),B("ALL"),Y("")}'
    )
    new_clear = (
        'ya=oe!=="ALL"||Be!=="ALL"||Ye!=="ALL"||ae!=="ALL"||ra!=="ALL"||ea!=="ALL"||He!=="ALL"||aa!=="ALL"||Le!=="ALL"||P.trim()!==""||p4LocalActive,'
        'v0=()=>{Ie("ALL"),ze("ALL"),Ue("ALL"),le("ALL"),l0("ALL"),Ea("ALL"),za("ALL"),Oa("ALL"),w(""),ge(!1),B("ALL"),Y(""),setP4Reset(r=>r+1)}'
    )
    html = replace_exact_once(html, old_clear, new_clear, "global_clear_filters_sync")

    # 7. Update header title with v3 badge
    old_h1 = 'n.jsx("h1",{className:"text-base md:text-lg font-bold tracking-tight text-[#0B2A14]",children:"Painel Regional · Blitz de SMS"})'
    new_h1 = 'n.jsxs("h1",{className:"text-base md:text-lg font-bold tracking-tight text-[#0B2A14]",children:["Painel Regional · Blitz de SMS",n.jsx("span",{className:"p4-ver-tag",children:"v3"})]})'
    html = replace_exact_once(html, old_h1, new_h1, "header_v3_tag")

    # 8. Add 4th tab button ("Pág. 4 · Não Conformes") identically styled to Pages 1-3
    old_tab3 = (
        'n.jsxs("button",{onClick:()=>A("PAGE3"),className:`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all cursor-pointer ${d==="PAGE3"?"bg-[#004415] text-[#FEDC00] shadow-xs":"text-[#55665A] hover:text-[#0B2A14]"}`,children:[n.jsx(_1,{className:"w-3.5 h-3.5"}),n.jsx("span",{children:"Pág. 3 · Pessoas por Base"})]})'
    )
    new_tab3_and_4 = (
        old_tab3
        + ',n.jsxs("button",{onClick:()=>A("PAGE4"),className:`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all cursor-pointer ${d==="PAGE4"?"bg-[#004415] text-[#FEDC00] shadow-xs":"text-[#55665A] hover:text-[#0B2A14]"}`,children:[n.jsx(H1,{className:"w-3.5 h-3.5"}),n.jsx("span",{children:"Pág. 4 · Não Conformes"})]})'
    )
    html = replace_exact_once(html, old_tab3, new_tab3_and_4, "nav_tab_page4")

    # 9. Render OpsulPage4NC when d === "PAGE4" (leaving Page 3 as fallback untouched)
    old_p3_branch = (
        '}):n.jsxs("div",{className:"space-y-3.5",children:[n.jsxs("section",{className:"bento-card px-4 py-3 flex flex-col gap-3",children:[n.jsxs("div",{className:"flex flex-wrap items-center justify-between gap-2",children:[n.jsxs("div",{className:"flex items-center gap-2 flex-wrap",children:[n.jsx(_1,{className:"w-4 h-4 text-[#004415]"}),n.jsx("h2",{className:"text-sm font-bold text-[#0B2A14]",children:"Controle de Participação por Base · Pessoas Logadas (SSO Entra ID)"})'
    )
    new_p4_and_p3_branch = (
        '}):d==="PAGE4"?n.jsx(OpsulPage4NC,{recordsNoBaseFilter:C0,recordsFiltered:ye,selectedBase:ae,onSelectBase:le,resetCounter:p4Reset,onLocalFilterChange:setP4LocalActive}):'
        'n.jsxs("div",{className:"space-y-3.5",children:[n.jsxs("section",{className:"bento-card px-4 py-3 flex flex-col gap-3",children:[n.jsxs("div",{className:"flex flex-wrap items-center justify-between gap-2",children:[n.jsxs("div",{className:"flex items-center gap-2 flex-wrap",children:[n.jsx(_1,{className:"w-4 h-4 text-[#004415]"}),n.jsx("h2",{className:"text-sm font-bold text-[#0B2A14]",children:"Controle de Participação por Base · Pessoas Logadas (SSO Entra ID)"})'
    )
    html = replace_exact_once(html, old_p3_branch, new_p4_and_p3_branch, "render_page4_branch")

    # 10. Validate JavaScript syntax before writing output
    if not skip_node_check:
        js_code = extract_module_script(html)
        verify_js_with_node(js_code)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8", newline="\n")

    print(f"[OK] Built v3 panel successfully")
    print(f"  Input : {input_path} ({original_len:,} chars)")
    print(f"  Output: {output_path} ({len(html):,} chars, +{len(html) - original_len:,} chars)")
    print(f"  Syntax: {'SKIPPED' if skip_node_check else 'node --check PASSED'}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build OPER_OPSUL Painel Regional Blitz de SMS v3 from v2 live HTML."
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help="Path to opsul_painel_regional_blitz_v2_live.html",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Output path for opsul_painel_regional_blitz_v3.html",
    )
    parser.add_argument(
        "--skip-node-check",
        action="store_true",
        help="Skip Node.js --check syntax validation of the module script",
    )
    args = parser.parse_args(argv)
    build_v3(args.input, args.output, skip_node_check=args.skip_node_check)
    return 0


if __name__ == "__main__":
    sys.exit(main())
