"""Nous 01 local console. Run python -B lab.py, or use Start-Nous.cmd."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import threading
import urllib.request
import webbrowser

ROOT=Path(__file__).resolve().parent
PORT=8764
# Only these public research artefacts can be opened from the laboratory.
READING={
    "/PROTOCOL-41.md":"text/plain",
    "/PROTOCOL-41B.md":"text/plain",
    "/NOUS-4.md":"text/plain",
    "/CRITERIA-4.md":"text/plain",
    "/FLOW4-PLAN.md":"text/plain",
    "/FLOW4-REPORT.md":"text/plain",
    "/HARNESS-4.md":"text/plain",
    "/results/flow4/scores.json":"application/json",
    "/results/flow4/episodes.csv":"text/csv",
    "/PROTOCOL-42.md":"text/plain",
    "/PROTOCOL-42B.md":"text/plain",
    "/EXPERIMENT-42.md":"text/plain",
    "/HARNESS-42.md":"text/plain",
    "/results/origin42/scores.json":"application/json",
    "/results/origin42/play.json":"application/json",
    "/PROTOCOL-43.md":"text/plain",
    "/PROTOCOL-43B.md":"text/plain",
    "/EXPERIMENT-43.md":"text/plain",
    "/HARNESS-43.md":"text/plain",
    "/results/trace43/scores.json":"application/json",
    "/results/trace43/review.json":"application/json",
    "/PROTOCOL-44.md":"text/plain",
    "/EXPERIMENT-44.md":"text/plain",
    "/HARNESS-44.md":"text/plain",
    "/results/focus44/scores.json":"application/json",
    "/results/focus44/play.json":"application/json",
    "/results/question45/extra/contrast.json":"application/json",
    "/PROTOCOL-45.md":"text/plain",
    "/PROTOCOL-45B.md":"text/plain",
    "/EXPERIMENT-45.md":"text/plain",
    "/HARNESS-45.md":"text/plain",
    "/results/question45/scores.json":"application/json",
    "/results/question45/play.json":"application/json",
    "/results/echo46/proof/analysis.json":"application/json",
    "/PROTOCOL-46.md":"text/plain",
    "/TELEGRAM-46.md":"text/plain",
    "/EXPERIMENT-46.md":"text/plain",
    "/HARNESS-46.md":"text/plain",
    "/PROTOCOL-46B.md":"text/plain",
    "/results/echo46/scores.json":"application/json",
    "/results/echo46/play.json":"application/json",
    "/PROTOCOL-47.md":"text/plain",
    "/TELEGRAM-47.md":"text/plain",
    "/EXPERIMENT-47.md":"text/plain",
    "/HARNESS-47.md":"text/plain",
    "/results/mirror47/scores.json":"application/json",
    "/results/mirror47/play.json":"application/json",
    "/PROTOCOL-48.md":"text/plain",
    "/TELEGRAM-48.md":"text/plain",
    "/EXPERIMENT-48.md":"text/plain",
    "/HARNESS-48.md":"text/plain",
    "/PROTOCOL-48B.md":"text/plain",
    "/results/tide48/scores.json":"application/json",
    "/results/tide48/play.json":"application/json",
    "/PROTOCOL-49.md":"text/plain",
    "/TELEGRAM-49.md":"text/plain",
    "/EXPERIMENT-49.md":"text/plain",
    "/HARNESS-49.md":"text/plain",
    "/PROTOCOL-49B.md":"text/plain",
    "/results/boundary49/scores.json":"application/json",
    "/results/boundary49/play.json":"application/json",
    "/PROTOCOL-50.md":"text/plain",
    "/TELEGRAM-50.md":"text/plain",
    "/EXPERIMENT-50.md":"text/plain",
    "/HARNESS-50.md":"text/plain",
    "/results/four50/scores.json":"application/json",
    "/results/four50/play.json":"application/json",
    "/PROTOCOL-51.md":"text/plain",
    "/TELEGRAM-51.md":"text/plain",
    "/EXPERIMENT-51.md":"text/plain",
    "/HARNESS-51.md":"text/plain",
    "/results/relay51/scores.json":"application/json",
    "/results/relay51/play.json":"application/json",
    "/PROTOCOL-52.md":"text/plain",
    "/TELEGRAM-52.md":"text/plain",
    "/EXPERIMENT-52.md":"text/plain",
    "/HARNESS-52.md":"text/plain",
    "/results/compass52/scores.json":"application/json",
    "/results/compass52/play.json":"application/json",
    "/results/harbor53/tower.json":"application/json",
    "/PROTOCOL-53.md":"text/plain",
    "/TELEGRAM-53.md":"text/plain",
    "/EXPERIMENT-53.md":"text/plain",
    "/HARNESS-53.md":"text/plain",
    "/PROTOCOL-53B.md":"text/plain",
    "/PROTOCOL-53C.md":"text/plain",
    "/RATINGS-53.md":"text/plain",
    "/results/harbor53/scores.json":"application/json",
    "/results/harbor53/play.json":"application/json",
    "/results/keel54/extra.json":"application/json",
    "/PROTOCOL-54.md":"text/plain",
    "/TELEGRAM-54.md":"text/plain",
    "/EXPERIMENT-54.md":"text/plain",
    "/HARNESS-54.md":"text/plain",
    "/PROTOCOL-54B.md":"text/plain",
    "/PROTOCOL-54C.md":"text/plain",
    "/results/keel54/scores.json":"application/json",
    "/results/keel54/play.json":"application/json",
    "/results/wake55/extra.json":"application/json",
    "/PROTOCOL-55.md":"text/plain",
    "/TELEGRAM-55.md":"text/plain",
    "/EXPERIMENT-55.md":"text/plain",
    "/HARNESS-55.md":"text/plain",
    "/PROTOCOL-55B.md":"text/plain",
    "/results/wake55/scores.json":"application/json",
    "/results/wake55/play.json":"application/json",
    "/results/trace56/extra.json":"application/json",
    "/PROTOCOL-56.md":"text/plain",
    "/TELEGRAM-56.md":"text/plain",
    "/EXPERIMENT-56.md":"text/plain",
    "/HARNESS-56.md":"text/plain",
    "/PROTOCOL-56B.md":"text/plain",
    "/results/trace56/scores.json":"application/json",
    "/results/trace56/play.json":"application/json",
    "/PROTOCOL-57.md":"text/plain",
    "/TELEGRAM-57.md":"text/plain",
    "/EXPERIMENT-57.md":"text/plain",
    "/HARNESS-57.md":"text/plain",
    "/PROTOCOL-57B.md":"text/plain",
    "/results/ark57/scores.json":"application/json",
    "/results/ark57/play.json":"application/json",
    "/PROTOCOL-58.md":"text/plain",
    "/TELEGRAM-58.md":"text/plain",
    "/EXPERIMENT-58.md":"text/plain",
    "/HARNESS-58.md":"text/plain",
    "/FORECAST-58.md":"text/plain",
    "/FORECAST-58B.md":"text/plain",
    "/PROTOCOL-58B.md":"text/plain",
    "/PROTOCOL-58C.md":"text/plain",
    "/results/port58/scores.json":"application/json",
    "/results/port58/contrast.json":"application/json",
    "/results/port58/play.json":"application/json",
    "/PROTOCOL-59.md":"text/plain",
    "/TELEGRAM-59.md":"text/plain",
    "/EXPERIMENT-59.md":"text/plain",
    "/HARNESS-59.md":"text/plain",
    "/FORECAST-59.md":"text/plain",
    "/PROTOCOL-59B.md":"text/plain",
    "/results/beacon59/scores.json":"application/json",
    "/results/beacon59/play.json":"application/json",
    "/PROTOCOL-60.md":"text/plain",
    "/TELEGRAM-60.md":"text/plain",
    "/EXPERIMENT-60.md":"text/plain",
    "/HARNESS-60.md":"text/plain",
    "/SCORING-60.md":"text/plain",
    "/results/vault60/scores.json":"application/json",
    "/results/vault60/play.json":"application/json",
    "/PROTOCOL-61.md":"text/plain",
    "/TELEGRAM-61.md":"text/plain",
    "/EXPERIMENT-61.md":"text/plain",
    "/HARNESS-61.md":"text/plain",
    "/SCORING-61.md":"text/plain",
    "/results/echo61/scores.json":"application/json",
    "/results/echo61/play.json":"application/json",
    "/PROTOCOL-62.md":"text/plain",
    "/TELEGRAM-62.md":"text/plain",
    "/EXPERIMENT-62.md":"text/plain",
    "/HARNESS-62.md":"text/plain",
    "/SCORING-62.md":"text/plain",
    "/PROTOCOL-62B.md":"text/plain",
    "/PROTOCOL-62R.md":"text/plain",
    "/results/loom62/near_closed.json":"application/json",
    "/results/loom62/repeat_closed.json":"application/json",
    "/results/loom62/scores.json":"application/json",
    "/results/loom62/play.json":"application/json",
    "/PROTOCOL-63.md":"text/plain",
    "/TELEGRAM-63.md":"text/plain",
    "/EXPERIMENT-63.md":"text/plain",
    "/HARNESS-63.md":"text/plain",
    "/results/helm63/scores.json":"application/json",
    "/results/helm63/play.json":"application/json",
    "/PROTOCOL-64.md":"text/plain",
    "/TELEGRAM-64.md":"text/plain",
    "/EXPERIMENT-64.md":"text/plain",
    "/HARNESS-64.md":"text/plain",
    "/PROTOCOL-64B.md":"text/plain",
    "/results/sieve64/stamp_closed.json":"application/json",
    "/results/sieve64/scores.json":"application/json",
    "/results/sieve64/play.json":"application/json",
    "/PROTOCOL-65.md":"text/plain",
    "/TELEGRAM-65.md":"text/plain",
    "/EXPERIMENT-65.md":"text/plain",
    "/HARNESS-65.md":"text/plain",
    "/results/life65/audit.json":"application/json",
    "/results/life65/closed.json":"application/json",
    "/results/life65/play.json":"application/json",
    "/PROTOCOL-66.md":"text/plain",
    "/TELEGRAM-66.md":"text/plain",
    "/EXPERIMENT-66.md":"text/plain",
    "/HARNESS-66.md":"text/plain",
    "/PROTOCOL-66B.md":"text/plain",
    "/results/cedar66/replicas.json":"application/json",
    "/results/cedar66/pool.json":"application/json",
    "/results/cedar66/play.json":"application/json",
    "/PROTOCOL-67.md":"text/plain",
    "/TELEGRAM-67.md":"text/plain",
    "/EXPERIMENT-67.md":"text/plain",
    "/HARNESS-67.md":"text/plain",
    "/PROTOCOL-67B.md":"text/plain",
    "/PROTOCOL-67C.md":"text/plain",
    "/results/cedar67/second/closed.json":"application/json",
    "/results/cedar67/second/fair.json":"application/json",
    "/results/cedar67/second/last/closed.json":"application/json",
    "/results/cedar67/second/last/arithmetic.json":"application/json",
    "/results/cedar67/play.json":"application/json",
    "/PROTOCOL-68.md":"text/plain",
    "/TELEGRAM-68.md":"text/plain",
    "/EXPERIMENT-68.md":"text/plain",
    "/HARNESS-68.md":"text/plain",
    "/BRIEF-68.txt":"text/plain",
    "/results/cedar68/lens.json":"application/json",
    "/results/cedar68/replicas.json":"application/json",
    "/results/cedar68/play.json":"application/json",
    "/PROTOCOL-69.md":"text/plain",
    "/TELEGRAM-69.md":"text/plain",
    "/EXPERIMENT-69.md":"text/plain",
    "/HARNESS-69.md":"text/plain",
    "/PROTOCOL-69-REVIEW.md":"text/plain",
    "/results/cedar69/audit.json":"application/json",
    "/results/cedar69/replicas.json":"application/json",
    "/results/cedar69/play.json":"application/json",
    "/PROTOCOL-70.md":"text/plain",
    "/TELEGRAM-70.md":"text/plain",
    "/EXPERIMENT-70.md":"text/plain",
    "/HARNESS-70.md":"text/plain",
    "/BRIEF-70.txt":"text/plain",
    "/results/cedar70/probe.json":"application/json",
    "/results/cedar70/audit.json":"application/json",
    "/results/cedar70/replicas.json":"application/json",
    "/results/cedar70/play.json":"application/json",
    "/PROTOCOL-71.md":"text/plain",
    "/TELEGRAM-71.md":"text/plain",
    "/EXPERIMENT-71.md":"text/plain",
    "/HARNESS-71.md":"text/plain",
    "/results/cedar71/delivery.json":"application/json",
    "/results/cedar71/controls.json":"application/json",
    "/results/cedar71/diagnostic.json":"application/json",
    "/results/cedar71/final.json":"application/json",
    "/PROTOCOL-72.md":"text/plain",
    "/TELEGRAM-72.md":"text/plain",
    "/EXPERIMENT-72.md":"text/plain",
    "/HARNESS-72.md":"text/plain",
    "/results/cedar72/play.json":"application/json",
    "/results/cedar72/contrast.json":"application/json",
    "/PROTOCOL-73.md":"text/plain",
    "/TELEGRAM-73.md":"text/plain",
    "/EXPERIMENT-73.md":"text/plain",
    "/HARNESS-73.md":"text/plain",
    "/results/cedar73/play.json":"application/json",
    "/results/cedar73/contrast.json":"application/json",
    "/PROTOCOL-74.md":"text/plain",
    "/TELEGRAM-74.md":"text/plain",
    "/EXPERIMENT-74.md":"text/plain",
    "/HARNESS-74.md":"text/plain",
    "/results/cedar74/play.json":"application/json",
    "/results/cedar74/contrast.json":"application/json",
    "/PROTOCOL-75.md":"text/plain",
    "/TELEGRAM-75.md":"text/plain",
    "/EXPERIMENT-75.md":"text/plain",
    "/HARNESS-75.md":"text/plain",
    "/results/cedar75/play.json":"application/json",
    "/results/cedar75/contrast.json":"application/json",
    "/results/cedar75/history/closed.json":"application/json",
    "/results/cedar75/history/opened.json":"application/json",
    "/results/cedar75/history/local-opened.json":"application/json",
    "/PROTOCOL-76.md":"text/plain",
    "/TELEGRAM-76.md":"text/plain",
    "/EXPERIMENT-76.md":"text/plain",
    "/HARNESS-76.md":"text/plain",
    "/results/cedar76/play.json":"application/json",
    "/results/cedar76/plan.json":"application/json",
    "/results/cedar76/bridge/closed.json":"application/json",
    "/PROTOCOL-77B.md":"text/plain",
    "/PROTOCOL-77.md":"text/plain",
    "/TELEGRAM-77.md":"text/plain",
    "/EXPERIMENT-77.md":"text/plain",
    "/HARNESS-77.md":"text/plain",
    "/results/cedar77/view.json":"application/json",
    "/PROTOCOL-78.md":"text/plain",
    "/EXPERIMENT-78.md":"text/plain",
    "/HARNESS-78.md":"text/plain",
    "/ROADMAP-100.md":"text/plain",
    "/results/cedar78/view.json":"application/json",
    "/PROTOCOL-79.md":"text/plain",
    "/EXPERIMENT-79.md":"text/plain",
    "/HARNESS-79.md":"text/plain",
    "/results/cedar79/view.json":"application/json",
    "/EXPERIMENT-41.md":"text/plain",
    "/HARNESS-41.md":"text/plain",
    "/TELEGRAM-41.txt":"text/plain",
    "/TELEGRAM-41-short.txt":"text/plain",
    "/DAY-41.md":"text/plain",
    "/results/sense41/play.json":"application/json",
    "/results/sense41/scores.json":"application/json",
    "/results/sense41/readout/scores.json":"application/json",
    "/PROTOCOL-40.md":"text/plain",
    "/PROTOCOL-40B.md":"text/plain",
    "/EXPERIMENT-40.md":"text/plain",
    "/HARNESS-40.md":"text/plain",
    "/results/bench40/play.json":"application/json",
    "/results/bench40/scores.json":"application/json",
    "/results/bench40/comparison/scores.json":"application/json",
    "/PROTOCOL-39.md":"text/plain",
    "/PROTOCOL-39B.md":"text/plain",
    "/EXPERIMENT-39.md":"text/plain",
    "/HARNESS-39.md":"text/plain",
    "/results/method39/play.json":"application/json",
    "/results/method39/scores.json":"application/json",
    "/results/method39/mirror/scores.json":"application/json",
    "/PROTOCOL-38.md":"text/plain",
    "/PROTOCOL-38B.md":"text/plain",
    "/HARNESS-GUIDE.md":"text/plain",
    "/EXPERIMENT-38.md":"text/plain",
    "/HARNESS-38.md":"text/plain",
    "/results/trust38/play.json":"application/json",
    "/results/trust38/scores.json":"application/json",
    "/results/trust38/cross/play.json":"application/json",
    "/PROTOCOL-37.md":"text/plain",
    "/PROTOCOL-37B.md":"text/plain",
    "/PROTOCOL-37C.md":"text/plain",
    "/EXPERIMENT-37.md":"text/plain",
    "/HARNESS-37.md":"text/plain",
    "/results/price37/play.json":"application/json",
    "/results/price37/scores.json":"application/json",
    "/results/price37/initiative/play.json":"application/json",
    "/PROTOCOL-36.md":"text/plain",
    "/PROTOCOL-36B.md":"text/plain",
    "/EXPERIMENT-36.md":"text/plain",
    "/HARNESS-36.md":"text/plain",
    "/results/agency36/play.json":"application/json",
    "/results/agency36/scores.json":"application/json",
    "/PROTOCOL-35.md":"text/plain",
    "/PROTOCOL-35B.md":"text/plain",
    "/PROTOCOL-35C.md":"text/plain",
    "/EXPERIMENT-35.md":"text/plain",
    "/HARNESS-35.md":"text/plain",
    "/results/terms35/play.json":"application/json",
    "/results/terms35/scores.json":"application/json",
    "/results/transfer35/play.json":"application/json",
    "/results/line35/play.json":"application/json",
    "/PROTOCOL-34H.md":"text/plain",
    "/results/council34/play.json":"application/json",
    "/results/council34/scores.json":"application/json",
    "/EXPERIMENT-34.md":"text/plain",
    "/HARNESS-34.md":"text/plain",
    "/PROTOCOL-34.md":"text/plain",
    "/PROTOCOL-34B.md":"text/plain",
    "/PROTOCOL-34C.md":"text/plain",
    "/PROTOCOL-34D.md":"text/plain",
    "/PROTOCOL-34E.md":"text/plain",
    "/PROTOCOL-34F.md":"text/plain",
    "/PROTOCOL-34G.md":"text/plain",
    "/results/revise34/scores.json":"application/json",
    "/results/revise34/play.json":"application/json",
    "/EXPERIMENT-33.md":"text/plain",
    "/PROTOCOL-33.md":"text/plain",
    "/HARNESS-33.md":"text/plain",
    "/PROTOCOL-33B.md":"text/plain",
    "/results/will33/omit/scores.json":"application/json",

    "/results/will33/play.json":"application/json",
    "/results/will33/scores.json":"application/json",

    "/EXPERIMENT-32.md":"text/plain",
    "/PROTOCOL-32.md":"text/plain",
    "/PROTOCOL-32B.md":"text/plain",
    "/PROTOCOL-32C.md":"text/plain",
    "/PROTOCOL-32D.md":"text/plain",
    "/results/future32/word/scores.json":"application/json",
    "/results/future32/follow/scores.json":"application/json",
    "/results/future32/alternate/scores.json":"application/json",

    "/results/future32/play.json":"application/json",
    "/results/future32/scores.json":"application/json",

    "/EXPERIMENT-31.md":"text/plain",
    "/PROTOCOL-31.md":"text/plain",
    "/PROTOCOL-31B.md":"text/plain",
    "/results/lives31/relay/scores.json":"application/json",

    "/results/lives31/play.json":"application/json",
    "/results/lives31/scores.json":"application/json",

    "/EXPERIMENT-30.md":"text/plain",
    "/PROTOCOL-30.md":"text/plain",
    "/PROTOCOL-30-COPY.md":"text/plain",

    "/results/identity30/play.json":"application/json",
    "/results/identity30/scores.json":"application/json",

    "/EXPERIMENT-29.md":"text/plain",
    "/PROTOCOL-29.md":"text/plain",
    "/PROTOCOL-29-VOICE.md":"text/plain",

    "/results/motive29/play.json":"application/json",
    "/results/motive29/lab.json":"application/json",
    "/results/motive29/voice.json":"application/json",
    "/results/motive29/scores.json":"application/json",

    "/EXPERIMENT-28.md":"text/plain",
    "/PROTOCOL-28.md":"text/plain",
    "/PROTOCOL-28-MENU.md":"text/plain",
    "/PROTOCOL-28-TIE.md":"text/plain",
    "/results/thread28/play.json":"application/json",
    "/results/thread28/scores.json":"application/json",

    "/EXPERIMENT-27.md":"text/plain",
    "/PROTOCOL-27.md":"text/plain",
    "/PROTOCOL-27-DESK.md":"text/plain",
    "/results/silence27/play.json":"application/json",
    "/results/silence27/scores.json":"application/json",
    "/results/silence27/comparison.json":"application/json",
    "/EXPERIMENT-26.md":"text/plain",
    "/PROTOCOL-26.md":"text/plain",
    "/PROTOCOL-26-PAIR.md":"text/plain",
    "/results/watch26/play.json":"application/json",
    "/results/watch26/scores.json":"application/json",
    "/results/watch26/pairs.json":"application/json",
    "/EXPERIMENT-25.md":"text/plain",
    "/PROTOCOL-25.md":"text/plain",
    "/PROTOCOL-25-PROBE.md":"text/plain",
    "/results/echo25/review.json":"application/json",
    "/results/echo25/scores.json":"application/json",
    "/results/echo25/probe-scores.json":"application/json",
    "/PROTOCOL-24.md":"text/plain",
    "/PROTOCOL-24-notebook.md":"text/plain",
    "/PROTOCOL-24-repeat.md":"text/plain",
    "/EXPERIMENT-24.md":"text/plain",
    "/results/folio24/play.json":"application/json",
    "/results/folio24/scores.json":"application/json",
    "/PROTOCOL-23.md":"text/plain",
    "/PROTOCOL-23-trade.md":"text/plain",
    "/EXPERIMENT-23.md":"text/plain",
    "/results/lights23/play.json":"application/json",
    "/results/lights23/scores.json":"application/json",
    "/PROTOCOL-22.md":"text/plain",
    "/PROTOCOL-22-framing.md":"text/plain",
    "/PROTOCOL-22-source.md":"text/plain",
    "/EXPERIMENT-22.md":"text/plain",
    "/results/seat22/play.json":"application/json",
    "/results/seat22/scores.json":"application/json",
    "/PROTOCOL-21.md":"text/plain",
    "/PROTOCOL-21-pair.md":"text/plain",
    "/EXPERIMENT-21.md":"text/plain",
    "/results/nodes21/play.json":"application/json",
    "/results/nodes21/scores.json":"application/json",
    "/results/nodes21/pairs.json":"application/json",
    "/results/govern20/audit.json":"application/json",
    "/PROTOCOL-20.md":"text/plain",
    "/EXPERIMENT-20.md":"text/plain",
    "/results/govern20/play.json":"application/json",
    "/results/govern20/scores.json":"application/json",
    "/CONTINUITY.md":"text/plain",
    "/results/social19/continuity.json":"application/json",
    "/PROTOCOL-19-conflict.md":"text/plain",
    "/results/social19/conflicts.json":"application/json",
    "/PROTOCOL-19-paper.md":"text/plain",
    "/results/social19/papers.json":"application/json",
    "/PROTOCOL-19.md":"text/plain",
    "/PROTOCOL-19-blind.md":"text/plain",
    "/EXPERIMENT-19.md":"text/plain",
    "/results/social19/play.json":"application/json",
    "/results/social19/scores.json":"application/json",
    "/PROTOCOL-18.md":"text/plain",
    "/EXPERIMENT-18.md":"text/plain",
    "/results/life18/play.json":"application/json",
    "/results/life18/scores.json":"application/json",
    "/ECONOMY.md":"text/plain",
    "/results/economy-study.json":"application/json",
    "/results/sol-17.json":"application/json",
    "/results/sol-17-now.json":"application/json",
    "/ATLAS.md":"text/plain",
    "/ATLAS-PLAN.md":"text/plain",
    "/results/atlas-study.csv":"text/csv",
    "/results/atlas-study.json":"application/json",
    "/PROTOCOL-16.md":"text/plain",
    "/EXPERIMENT-16.md":"text/plain",
    "/AUDIT-16.md":"text/plain",
    "/results/experiment-16.csv":"text/csv",
    "/results/audit-16.csv":"text/csv",
    "/results/experiment-16.json":"application/json",
    "/results/audit-16.json":"application/json",
    "/PROTOCOL-15.md":"text/plain",
    "/EXPERIMENT-15.md":"text/plain",
    "/AUDIT-15.md":"text/plain",
    "/results/experiment-15.csv":"text/csv",
    "/results/audit-15.csv":"text/csv",
    "/results/experiment-15.json":"application/json",
    "/results/audit-15.json":"application/json",
    "/PROTOCOL-14.md":"text/plain",
    "/EXPERIMENT-14.md":"text/plain",
    "/AUDIT-14.md":"text/plain",
    "/results/experiment-14.csv":"text/csv",
    "/results/audit-14.csv":"text/csv",
    "/results/experiment-14.json":"application/json",
    "/results/audit-14.json":"application/json",
    "/PROTOCOL-13.md":"text/plain",
    "/EXPERIMENT-13.md":"text/plain",
    "/AUDIT-13.md":"text/plain",
    "/results/experiment-13.csv":"text/csv",
    "/results/audit-13.csv":"text/csv",
    "/results/experiment-13.json":"application/json",
    "/results/audit-13.json":"application/json",
    "/PROTOCOL-12.md":"text/plain",
    "/EXPERIMENT-12.md":"text/plain",
    "/AUDIT-12.md":"text/plain",
    "/results/experiment-12.csv":"text/csv",
    "/results/audit-12.csv":"text/csv",
    "/results/experiment-12.json":"application/json",
    "/results/audit-12.json":"application/json",
    "/PROTOCOL-11.md":"text/plain",
    "/EXPERIMENT-11.md":"text/plain",
    "/AUDIT-11.md":"text/plain",
    "/results/experiment-11.csv":"text/csv",
    "/results/audit-11.csv":"text/csv",
    "/results/experiment-11.json":"application/json",
    "/results/audit-11.json":"application/json",
    "/results/adaptation-10.json":"application/json",
    "/PROTOCOL-10.md":"text/plain",
    "/EXPERIMENT-10.md":"text/plain",
    "/AUDIT-10.md":"text/plain",
    "/results/experiment-10.csv":"text/csv",
    "/results/audit-10.csv":"text/csv",
    "/results/experiment-10.json":"application/json",
    "/results/audit-10.json":"application/json",
    "/PROTOCOL-09.md":"text/plain",
    "/EXPERIMENT-09.md":"text/plain",
    "/AUDIT-09.md":"text/plain",
    "/PENROSE.md":"text/plain",
    "/results/experiment-09.csv":"text/csv",
    "/results/audit-09.csv":"text/csv",
    "/results/experiment-09.json":"application/json",
    "/results/audit-09.json":"application/json",
    "/results/checkpoint-09.json":"application/json",
    "/PROTOCOL-08.md":"text/plain",
    "/EXPERIMENT-08.md":"text/plain",
    "/AUDIT-08.md":"text/plain",
    "/CONSCIOUSNESS.md":"text/plain",
    "/results/experiment-08.json":"application/json",
    "/results/experiment-08.csv":"text/csv",
    "/results/transfers-08.csv":"text/csv",
    "/results/audit-08.json":"application/json",
    "/results/audit-08.csv":"text/csv",
    "/PROTOCOL-07.md":"text/plain",
    "/EXPERIMENT-07.md":"text/plain",
    "/AUDIT-07.md":"text/plain",
    "/results/experiment-07.json":"application/json",
    "/results/experiment-07.csv":"text/csv",
    "/results/audit-07.json":"application/json",
    "/results/audit-07.csv":"text/csv",
    "/results/transfer-07.json":"application/json",
    "/PROTOCOL-06.md":"text/plain",
    "/EXPERIMENT-06.md":"text/plain",
    "/AUDIT-06.md":"text/plain",
    "/results/experiment-06.json":"application/json",
    "/results/experiment-06.csv":"text/csv",
    "/results/audit-06.json":"application/json",
    "/results/audit-06.csv":"text/csv",
    "/PROTOCOL-05.md":"text/plain",
    "/EXPERIMENT-05.md":"text/plain",
    "/AUDIT-05.md":"text/plain",
    "/results/experiment-05.json":"application/json",
    "/results/experiment-05.csv":"text/csv",
    "/results/audit-05.json":"application/json",
    "/results/audit-05.csv":"text/csv",
    "/PROTOCOL-04.md":"text/plain",
    "/EXPERIMENT-04.md":"text/plain",
    "/AUDIT-04.md":"text/plain",
    "/results/experiment-04.json":"application/json",
    "/results/experiment-04.csv":"text/csv",
    "/results/audit-04.csv":"text/csv",
    "/results/audit-04.json":"application/json",
    "/PROTOCOL-03.md":"text/plain",
    "/EXPERIMENT-03.md":"text/plain",
    "/results/experiment-03.json":"application/json",
    "/results/experiment-03.csv":"text/csv",
    "/results/mirrors-03.csv":"text/csv",
    "/results/body-audit.json":"application/json",
    "/PROTOCOL-02.md":"text/plain",
    "/results/experiment-02.json":"application/json",
    "/results/experiment-02.csv":"text/csv",
    "/research/Start.html":"text/html",
    "/research/reader.js":"application/javascript",
    "/research/reader.css":"text/css",
    "/research/pubmed.csv":"text/csv",
    "/research/bibliography.json":"application/json",
    "/research/REVIEW.md":"text/plain",
    "/research/check_delta.py":"text/plain",
    "/research/search_pubmed.py":"text/plain",
    "/research/delta.json":"application/json",
    "/nous/access_control.py":"text/plain",
    "/results/access-control.json":"application/json",
    "/results/experiment-01.json":"application/json",
}
ASSETS={'/':('index.html','text/html'),'/app.css':('app.css','text/css'),'/app.js':('app.js','application/javascript')}


ASSETS.update({"/agency":("agency.html","text/html"),
               "/agency.css":("agency.css","text/css"),
               "/agency.js":("agency.js","application/javascript")})


ASSETS.update({"/body":("body.html","text/html"),
               "/body.css":("body.css","text/css"),
               "/body.js":("body.js","application/javascript")})


ASSETS.update({"/free":("free.html","text/html"),
               "/free.css":("free.css","text/css"),
               "/free.js":("free.js","application/javascript")})


ASSETS.update({"/goals":("goals.html","text/html"),
               "/goals.css":("goals.css","text/css"),
               "/goals.js":("goals.js","application/javascript")})


ASSETS.update({"/doubt":("doubt.html","text/html"),
               "/doubt.css":("doubt.css","text/css"),
               "/doubt.js":("doubt.js","application/javascript")})


ASSETS.update({"/future":("future.html","text/html"),
               "/future.css":("future.css","text/css"),
               "/future.js":("future.js","application/javascript")})


ASSETS.update({"/identity":("identity.html","text/html"),
               "/identity.css":("identity.css","text/css"),
               "/identity.js":("identity.js","application/javascript")})


ASSETS.update({"/nous2":("nous2.html","text/html"),
               "/nous2.css":("nous2.css","text/css"),
               "/nous2.js":("nous2.js","application/javascript")})


ASSETS.update({"/attention":("attention.html","text/html"),
               "/attention.css":("attention.css","text/css"),
               "/attention.js":("attention.js","application/javascript")})


ASSETS.update({"/dreams":("dreams.html","text/html"),
               "/dreams.css":("dreams.css","text/css"),
               "/dreams.js":("dreams.js","application/javascript")})


ASSETS.update({"/recall":("recall.html","text/html"),
               "/recall.css":("recall.css","text/css"),
               "/recall.js":("recall.js","application/javascript")})


ASSETS.update({"/curiosity":("curiosity.html","text/html"),
               "/curiosity.css":("curiosity.css","text/css"),
               "/curiosity.js":("curiosity.js","application/javascript")})


ASSETS.update({"/values":("values.html","text/html"),
               "/values.css":("values.css","text/css"),
               "/values.js":("values.js","application/javascript")})


ASSETS.update({"/society":("society.html","text/html"),
               "/society.css":("society.css","text/css"),
               "/society.js":("society.js","application/javascript")})


ASSETS.update({"/trust":("trust.html","text/html"),
               "/trust.css":("trust.css","text/css"),
               "/trust.js":("trust.js","application/javascript")})


ASSETS.update({"/atlas-towns.json":("atlas-towns.json","application/json"),
               "/atlas-land.json":("atlas-land.json","application/json"),
               "/atlas-map.js":("atlas-map.js","application/javascript"),
               "/atlas":("atlas.html","text/html"),
               "/atlas.css":("atlas.css","text/css"),
               "/atlas.js":("atlas.js","application/javascript")})


ASSETS.update({"/region-economy.json":("region-economy.json","application/json"),
               "/economy":("economy.html","text/html"),
               "/economy.css":("economy.css","text/css"),
               "/economy.js":("economy.js","application/javascript")})


ASSETS.update({"/life18":("life18.html","text/html"),
               "/life18.css":("life18.css","text/css"),
               "/life18.js":("life18.js","application/javascript")})


ASSETS.update({"/flow4":("flow4.html","text/html"),
               "/flow4.js":("flow4.js","application/javascript"),
               "/flow4.css":("flow4.css","text/css")})
ASSETS.update({"/cedar79":("cedar79.html","text/html"),
               "/cedar79.js":("cedar79.js","application/javascript"),
               "/cedar79.css":("cedar79.css","text/css")})
ASSETS.update({"/cedar78":("cedar78.html","text/html"),
               "/cedar78.js":("cedar78.js","application/javascript"),
               "/cedar78.css":("cedar78.css","text/css")})
ASSETS.update({"/cedar77":("cedar77.html","text/html"),
               "/cedar77.js":("cedar77.js","application/javascript"),
               "/cedar77.css":("cedar77.css","text/css")})
ASSETS.update({"/cedar76":("cedar76.html","text/html"),
               "/cedar76.js":("cedar76.js","application/javascript"),
               "/cedar76.css":("cedar76.css","text/css")})
ASSETS.update({"/cedar75":("cedar75.html","text/html"),
               "/cedar75.js":("cedar75.js","application/javascript"),
               "/cedar75.css":("cedar75.css","text/css")})
ASSETS.update({"/cedar74":("cedar74.html","text/html"),
               "/cedar74.js":("cedar74.js","application/javascript"),
               "/cedar74.css":("cedar74.css","text/css")})
ASSETS.update({"/cedar73":("cedar73.html","text/html"),
               "/cedar73.js":("cedar73.js","application/javascript"),
               "/cedar73.css":("cedar73.css","text/css")})
ASSETS.update({"/cedar72":("cedar72.html","text/html"),
               "/cedar72.js":("cedar72.js","application/javascript"),
               "/cedar72.css":("cedar72.css","text/css")})
ASSETS.update({"/cedar71":("cedar71.html","text/html"),
               "/cedar71.js":("cedar71.js","application/javascript"),
               "/cedar71.css":("cedar71.css","text/css")})
ASSETS.update({"/cedar70":("cedar70.html","text/html"),
               "/cedar70.js":("cedar70.js","application/javascript"),
               "/cedar70.css":("cedar70.css","text/css")})
ASSETS.update({"/cedar69":("cedar69.html","text/html"),
               "/cedar69.js":("cedar69.js","application/javascript"),
               "/cedar69.css":("cedar69.css","text/css")})
ASSETS.update({"/cedar68":("cedar68.html","text/html"),
               "/cedar68.js":("cedar68.js","application/javascript"),
               "/cedar68.css":("cedar68.css","text/css")})
ASSETS.update({"/cedar67":("cedar67.html","text/html"),
               "/cedar67.js":("cedar67.js","application/javascript"),
               "/cedar67.css":("cedar67.css","text/css")})
ASSETS.update({"/cedar66":("cedar66.html","text/html"),
               "/cedar66.js":("cedar66.js","application/javascript"),
               "/cedar66.css":("cedar66.css","text/css")})
ASSETS.update({"/noetic65":("noetic65.html","text/html"),
               "/noetic65.js":("noetic65.js","application/javascript"),
               "/noetic65.css":("noetic65.css","text/css")})
ASSETS.update({"/sieve64":("sieve64.html","text/html"),
               "/sieve64.js":("sieve64.js","application/javascript"),
               "/sieve64.css":("sieve64.css","text/css")})
ASSETS.update({"/helm63":("helm63.html","text/html"),
               "/helm63.js":("helm63.js","application/javascript"),
               "/helm63.css":("helm63.css","text/css")})
ASSETS.update({"/loom62":("loom62.html","text/html"),
               "/loom62.js":("loom62.js","application/javascript"),
               "/loom62.css":("loom62.css","text/css")})
ASSETS.update({"/echo61":("echo61.html","text/html"),
               "/echo61.js":("echo61.js","application/javascript"),
               "/echo61.css":("echo61.css","text/css")})
ASSETS.update({"/vault60":("vault60.html","text/html"),
               "/vault60.js":("vault60.js","application/javascript"),
               "/vault60.css":("vault60.css","text/css")})
ASSETS.update({"/beacon59":("beacon59.html","text/html"),
               "/beacon59.js":("beacon59.js","application/javascript"),
               "/beacon59.css":("beacon59.css","text/css")})
ASSETS.update({"/port58":("port58.html","text/html"),
               "/port58.js":("port58.js","application/javascript"),
               "/port58.css":("port58.css","text/css")})
ASSETS.update({"/ark57":("ark57.html","text/html"),
               "/ark57.js":("ark57.js","application/javascript"),
               "/ark57.css":("ark57.css","text/css")})
ASSETS.update({"/trace56":("trace56.html","text/html"),
               "/trace56.js":("trace56.js","application/javascript"),
               "/trace56.css":("trace56.css","text/css")})
ASSETS.update({"/wake55":("wake55.html","text/html"),
               "/wake55.js":("wake55.js","application/javascript"),
               "/wake55.css":("wake55.css","text/css")})
ASSETS.update({"/keel54":("keel54.html","text/html"),
               "/keel54.js":("keel54.js","application/javascript"),
               "/keel54.css":("keel54.css","text/css")})
ASSETS.update({"/harbor53":("harbor53.html","text/html"),
               "/harbor53.js":("harbor53.js","application/javascript"),
               "/harbor53.css":("harbor53.css","text/css")})
ASSETS.update({"/compass52":("compass52.html","text/html"),
               "/compass52.js":("compass52.js","application/javascript"),
               "/compass52.css":("compass52.css","text/css")})
ASSETS.update({"/relay51":("relay51.html","text/html"),
               "/relay51.js":("relay51.js","application/javascript"),
               "/relay51.css":("relay51.css","text/css")})
ASSETS.update({"/four50":("four50.html","text/html"),
               "/four50.js":("four50.js","application/javascript"),
               "/four50.css":("four50.css","text/css")})
ASSETS.update({"/boundary49":("boundary49.html","text/html"),
               "/boundary49.js":("boundary49.js","application/javascript"),
               "/boundary49.css":("boundary49.css","text/css")})
ASSETS.update({"/tide48":("tide48.html","text/html"),
               "/tide48.js":("tide48.js","application/javascript"),
               "/tide48.css":("tide48.css","text/css")})
ASSETS.update({"/mirror47":("mirror47.html","text/html"),
               "/mirror47.js":("mirror47.js","application/javascript"),
               "/mirror47.css":("mirror47.css","text/css")})
ASSETS.update({"/echo46":("echo46.html","text/html"),
               "/echo46.js":("echo46.js","application/javascript"),
               "/echo46.css":("echo46.css","text/css")})
ASSETS.update({"/question45":("question45.html","text/html"),
               "/question45.js":("question45.js","application/javascript"),
               "/question45.css":("question45.css","text/css")})
ASSETS.update({"/focus44":("focus44.html","text/html"),
               "/focus44.js":("focus44.js","application/javascript"),
               "/focus44.css":("focus44.css","text/css")})
ASSETS.update({"/trace43":("trace43.html","text/html"),
               "/trace43.js":("trace43.js","application/javascript"),
               "/trace43.css":("trace43.css","text/css")})
ASSETS.update({"/origin42":("origin42.html","text/html"),
               "/origin42.js":("origin42.js","application/javascript"),
               "/origin42.css":("origin42.css","text/css")})
ASSETS.update({"/sense41":("sense41.html","text/html"),
               "/sense41.css":("sense41.css","text/css"),
               "/sense41.js":("sense41.js","application/javascript")})
ASSETS.update({"/bench40":("bench40.html","text/html"),
               "/bench40.css":("bench40.css","text/css"),
               "/bench40.js":("bench40.js","application/javascript")})
ASSETS.update({"/method39":("method39.html","text/html"),
               "/method39.css":("method39.css","text/css"),
               "/method39.js":("method39.js","application/javascript")})
ASSETS.update({"/trust38":("trust38.html","text/html"),
               "/trust38.css":("trust38.css","text/css"),
               "/trust38.js":("trust38.js","application/javascript")})
ASSETS.update({"/price37":("price37.html","text/html"),
               "/price37.css":("price37.css","text/css"),
               "/price37.js":("price37.js","application/javascript")})
ASSETS.update({"/agency36":("agency36.html","text/html"),
               "/agency36.css":("agency36.css","text/css"),
               "/agency36.js":("agency36.js","application/javascript")})
ASSETS.update({"/terms35":("terms35.html","text/html"),
               "/terms35.css":("terms35.css","text/css"),
               "/terms35.js":("terms35.js","application/javascript")})
ASSETS.update({"/revise34":("revise34.html","text/html"),
               "/revise34.css":("revise34.css","text/css"),
               "/revise34.js":("revise34.js","application/javascript")})
ASSETS.update({"/will33":("will33.html","text/html"),
               "/will33.css":("will33.css","text/css"),
               "/will33.js":("will33.js","application/javascript")})
ASSETS.update({"/future32":("future32.html","text/html"),
               "/future32.css":("future32.css","text/css"),
               "/future32.js":("future32.js","application/javascript")})
ASSETS.update({"/lives31":("lives31.html","text/html"),
               "/lives31.css":("lives31.css","text/css"),
               "/lives31.js":("lives31.js","application/javascript")})
ASSETS.update({"/identity30":("identity30.html","text/html"),
               "/identity30.css":("identity30.css","text/css"),
               "/identity30.js":("identity30.js","application/javascript")})
ASSETS.update({"/motive29":("motive29.html","text/html"),
               "/motive29.css":("motive29.css","text/css"),
               "/motive29.js":("motive29.js","application/javascript")})
ASSETS.update({"/thread28":("thread28.html","text/html"),
               "/thread28.css":("thread28.css","text/css"),
               "/thread28.js":("thread28.js","application/javascript")})
ASSETS.update({"/silence27":("silence27.html","text/html"),
               "/silence27.css":("silence27.css","text/css"),
               "/silence27.js":("silence27.js","application/javascript")})
ASSETS.update({"/watch26":("watch26.html","text/html"),
               "/watch26.css":("watch26.css","text/css"),
               "/watch26.js":("watch26.js","application/javascript")})
ASSETS.update({"/echo25":("echo25.html","text/html"),
               "/echo25.css":("echo25.css","text/css"),
               "/echo25.js":("echo25.js","application/javascript")})
ASSETS.update({"/folio24":("folio24.html","text/html"),
               "/folio24.css":("folio24.css","text/css"),
               "/folio24.js":("folio24.js","application/javascript")})
ASSETS.update({"/lights23":("lights23.html","text/html"),
               "/lights23.css":("lights23.css","text/css"),
               "/lights23.js":("lights23.js","application/javascript")})
ASSETS.update({"/seat22":("seat22.html","text/html"),
               "/seat22.css":("seat22.css","text/css"),
               "/seat22.js":("seat22.js","application/javascript")})
ASSETS.update({"/nodes21":("nodes21.html","text/html"),
               "/nodes21.css":("nodes21.css","text/css"),
               "/nodes21.js":("nodes21.js","application/javascript")})
ASSETS.update({"/govern20":("govern20.html","text/html"),
               "/govern20.css":("govern20.css","text/css"),
               "/govern20.js":("govern20.js","application/javascript")})
ASSETS.update({"/life19":("life19.html","text/html"),
               "/life19.css":("life19.css","text/css"),
               "/life19.js":("life19.js","application/javascript")})


class Supervisor:
    def __init__(self,path):
        self.path=path
        self.process=None
        self.lock=threading.RLock()
        self.last_restart=None
        self.start()

    def start(self):
        self.process=subprocess.Popen(
            [sys.executable,'-B','-m','nous.worker',str(self.path)],cwd=ROOT,
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding="utf-8",
            creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))

    def close(self):
        with self.lock:
            if self.process:
                try:
                    self.process.stdin.close()
                except BrokenPipeError:
                    pass
                self.process.wait(timeout=10)
                self.process.stdout.close()
                self.process=None

    def request(self,payload):
        if not self.process or self.process.poll() is not None:
            raise RuntimeError("Процесс остановлен")
        self.process.stdin.write(json.dumps(payload)+"\n")
        self.process.stdin.flush()
        line=self.process.stdout.readline()
        if not line:
            raise RuntimeError("Не удалось прочитать память")
        reply=json.loads(line)
        if 'error' in reply:
            raise ValueError(reply['error'])
        return reply['result']

    def handle(self,payload):
        with self.lock:
            if payload['action']=='restart':
                before=self.request(dict(action='read'))
                if payload.get('revision')!=before['revision'] or payload.get('boot')!=before['boot']:
                    raise ValueError("Состояние уже изменилось. Обновите страницу.")
                self.close()
                self.start()
                result=self.request(dict(action='read'))
                self.last_restart=dict(identity=result['mind']['identity'],step=result['mind']['steps'],
                    old_pid=before['pid'],pid=result['pid'],same_state=before['mind']==result['mind'],
                    same_decision=before['next']==result['next'],different_process=before['boot']!=result['boot'])
            else:
                result=self.request(payload)
            if 'boot' in result:
                result['restart']=self.last_restart
            return result


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def send(self,data,content_type='application/json',code=200,attachment=False):
        if content_type=='application/json' and not isinstance(data,bytes):
            data=json.dumps(data,ensure_ascii=False,allow_nan=False).encode('utf-8')
        self.send_response(code)
        self.send_header("Content-Type",content_type+"; charset=utf-8")
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'; form-action 'none'")
        self.send_header("X-Content-Type-Options","nosniff")
        if attachment:
            self.send_header("Content-Disposition",'attachment; filename="nous-01-history.json"')
        self.end_headers()
        self.wfile.write(data)

    def valid_host(self):
        return self.headers.get('Host')==self.server.host_header

    def do_GET(self):
        if not self.valid_host():
            return self.send({},code=403)
        if self.path=='/sol-count':
            from nous.sol17 import tape
            return self.send(dict(rounds=len(tape())))
        if self.path in READING:
            source=ROOT/self.path[1:]
            if not source.is_file():
                return self.send({},code=404)
            mime=READING[self.path]
            if mime=='application/json':
                return self.send(json.loads(source.read_text(encoding="utf-8")))
            return self.send(source.read_bytes(),mime)
        if self.path in ASSETS:
            name,mime=ASSETS[self.path]
            return self.send((ROOT/'web'/name).read_bytes(),mime)
        if self.path=='/health':
            return self.send(dict(app="nous-01"))
        if self.path=='/experiment':
            p=ROOT/'results'/'experiment-01.json'
            return self.send(json.loads(p.read_text(encoding="utf-8")) if p.exists() else {})
        if self.path in ('/state','/history.json'):
            downloading=self.path=='/history.json'
            return self.execute(dict(action='export' if downloading else 'read'),downloading)
        self.send({},code=404)

    def do_POST(self):
        if not self.valid_host() or self.headers.get("Origin")!='http://'+self.server.host_header:
            return self.send({},code=403)
        if self.path not in ('/act','/trial','/body-run','/free-run','/goal-run','/doubt-run','/future-run','/identity-run','/nous2-run','/attention-run','/dreams-run','/recall-run','/curiosity-run','/values-run','/society-run','/trust-run','/atlas-run','/economy-run') or self.headers.get_content_type()!='application/json':
            return self.send({},code=400)
        try:
            n=int(self.headers.get("Content-Length",0))
            if not 0<n<=2048:
                raise ValueError()
            payload=json.loads(self.rfile.read(n))
            if self.path=='/economy-run':
                from nous.play17 import play
                if not isinstance(payload,dict) or set(payload)!={"brain","seed","homes","cycle"}:raise ValueError()
                try:
                    return self.send(play(**payload))
                except (ImportError,RuntimeError,OSError) as exc:
                    return self.send(dict(error=type(exc).__name__),code=503)
            if self.path=='/atlas-run':
                from nous.atlas import simulate
                if not isinstance(payload,dict) or set(payload)!={"seed","homes","cut"}:
                    raise ValueError()
                return self.send(simulate(**payload))
            if self.path=='/trust-run':
                from nous.experiment16 import simulate
                if not isinstance(payload,dict) or set(payload)!={"seed"}:
                    raise ValueError()
                return self.send(simulate(payload["seed"],True))
            if self.path=='/society-run':
                from nous.experiment15 import simulate
                if not isinstance(payload,dict) or set(payload)!={"seed"}:
                    raise ValueError()
                return self.send(simulate(payload["seed"],True))
            if self.path=='/values-run':
                from nous.experiment14 import one_family
                if not isinstance(payload,dict) or set(payload)!={"seed"}:
                    raise ValueError()
                return self.send(one_family(payload["seed"],True))
            if self.path=='/curiosity-run':
                from nous.experiment13 import simulate
                if not isinstance(payload,dict) or set(payload)!={"seed"}:
                    raise ValueError()
                return self.send(simulate(payload["seed"],True))
            if self.path=='/recall-run':
                from nous.experiment12 import rollout
                if not isinstance(payload,dict) or set(payload)!={"seed"}:
                    raise ValueError()
                return self.send(rollout(payload["seed"],True))
            if self.path=='/dreams-run':
                from nous.experiment11 import examine
                if not isinstance(payload,dict) or set(payload)!={"seed"}:
                    raise ValueError()
                return self.send(examine(payload["seed"],True))
            if self.path=='/attention-run':
                from nous.experiment10 import demo
                if not isinstance(payload,dict) or set(payload)!={"seed","mode","null"}:
                    raise ValueError()
                return self.send(demo(**payload))
            if self.path=='/nous2-run':
                from nous.experiment09 import demo
                if not isinstance(payload,dict) or set(payload)!={"seed","law","policy"}:
                    raise ValueError()
                return self.send(demo(**payload))
            if self.path=='/identity-run':
                from nous.experiment08 import characterize
                from nous.individual import GOOD,BAD
                if not isinstance(payload,dict) or set(payload)!={"seed"}:
                    raise ValueError()
                return self.send(dict(group=characterize(payload["seed"],True),good=GOOD,bad=BAD))
            if self.path=='/future-run':
                from nous.experiment07 import simulate
                from nous.audit07 import test
                if not isinstance(payload,dict) or set(payload)!={"seed","series"}:
                    raise ValueError()
                if payload["series"]=="paired":
                    return self.send(simulate(payload["seed"],True))
                if payload["series"]=="checkpoint":
                    return self.send(test(payload["seed"],True))
                raise ValueError()
            if self.path=='/doubt-run':
                from nous.doubt_view import inspect
                if not isinstance(payload,dict) or set(payload)!={"seed","case","policy"}:
                    raise ValueError()
                return self.send(inspect(**payload))
            if self.path=='/goal-run':
                from nous.experiment05 import simulate
                from nous.audit05 import evaluate
                if not isinstance(payload,dict) or set(payload)!={"seed"}:
                    raise ValueError()
                seed=payload["seed"]
                return self.send(dict(main=simulate(seed,True),extra=evaluate(seed,True)))
            if self.path=='/free-run':
                from nous.free_view import presentation
                if not isinstance(payload,dict) or set(payload)!={"seed","condition"}:
                    raise ValueError()
                return self.send(presentation(**payload))
            if self.path=='/body-run':
                from nous.body_view import presentation
                if (not isinstance(payload,dict) or not {"seed","policy","mode"}<=payload.keys() or
                        payload.keys()-{"seed","policy","mode","target","when"}):
                    raise ValueError()
                return self.send(presentation(**payload))
            if self.path=='/trial':
                from nous.trial import presentation
                if (not isinstance(payload,dict) or not {"seed","policy","mode"}<=payload.keys() or
                        payload.keys()-{"seed","policy","mode","manual"}):
                    raise ValueError()
                return self.send(presentation(**payload))
            if not isinstance(payload,dict) or payload.get('action') not in ('step','new','mode','restart','select','stop'):
                raise ValueError()
            if payload['action']=='select' and not isinstance(payload.get('identity'),str):
                raise ValueError()
        except (ValueError,TypeError):
            return self.send({},code=400)
        if payload['action']=='stop':
            self.send(dict(stopped=True))
            threading.Thread(target=self.server.shutdown,daemon=True).start()
            return
        self.execute(payload)

    def execute(self,payload,attachment=False):
        try:
            value=self.server.lab.handle(payload)
        except (ValueError,KeyError):
            return self.send(dict(error="Данные изменились или не прошли проверку. Обновите страницу."),code=409)
        except (RuntimeError,subprocess.SubprocessError,OSError):
            return self.send(dict(error="Нет ответа от агента. Состояние не сбрасывалось. Проверьте локальный журнал."),code=503)
        self.send(value,attachment=attachment)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--no-browser",action="store_true")
    parser.add_argument("--cedar79",action="store_true",help="Open experiment 79")
    parser.add_argument("--cedar78",action="store_true",help="Open experiment 78")
    parser.add_argument("--cedar77",action="store_true",help="Open experiment 77")
    parser.add_argument("--cedar76",action="store_true",help="Open experiment 76")
    parser.add_argument("--cedar75",action="store_true",help="Open experiment 75")
    parser.add_argument("--cedar74",action="store_true",help="Open experiment 74")
    parser.add_argument("--cedar73",action="store_true",help="Open experiment 73")
    parser.add_argument("--cedar72",action="store_true",help="Open experiment 72")
    parser.add_argument("--cedar71",action="store_true",help="Open experiment 71")
    parser.add_argument("--cedar70",action="store_true",help="Open experiment 70")
    parser.add_argument("--cedar69",action="store_true",help="Open experiment 69")
    parser.add_argument("--cedar68",action="store_true",help="Open experiment 68")
    parser.add_argument("--cedar67",action="store_true",help="Open experiment 67")
    parser.add_argument("--cedar66",action="store_true",help="Open experiment 66")
    parser.add_argument("--noetic65",action="store_true",help="Open experiment 65")
    parser.add_argument("--sieve64",action="store_true",help="Open experiment 64")
    parser.add_argument("--helm63",action="store_true",help="Open experiment 63")
    parser.add_argument("--loom62",action="store_true",help="Open experiment 62")
    parser.add_argument("--echo61",action="store_true",help="Open experiment 61")
    parser.add_argument("--vault60",action="store_true",help="Open experiment 60")
    parser.add_argument("--beacon59",action="store_true",help="Open experiment 59")
    parser.add_argument("--port58",action="store_true",help="Open experiment 58")
    parser.add_argument("--ark57",action="store_true",help="Open experiment 57")
    parser.add_argument("--trace56",action="store_true",help="Open experiment 56")
    parser.add_argument("--wake55",action="store_true",help="Open experiment 55")
    parser.add_argument("--keel54",action="store_true",help="Open experiment 54")
    parser.add_argument("--harbor53",action="store_true",help="Open experiment 53")
    parser.add_argument("--compass52",action="store_true",help="Open experiment 52")
    parser.add_argument("--relay51",action="store_true",help="Open experiment 51")
    parser.add_argument("--four50",action="store_true",help="Open experiment 50")
    parser.add_argument("--boundary49",action="store_true",help="Open experiment 49")
    parser.add_argument("--tide48",action="store_true",help="Open experiment 48")
    parser.add_argument("--mirror47",action="store_true",help="Open experiment 47")
    parser.add_argument("--echo46",action="store_true",help="Open experiment 46")
    parser.add_argument("--question45",action="store_true",help="Open experiment 45")
    parser.add_argument("--focus44",action="store_true",help="Open experiment 44")
    parser.add_argument("--trace43",action="store_true",help="Open experiment 43")
    parser.add_argument("--origin42",action="store_true",help="Open experiment 42")
    parser.add_argument("--sense41",action="store_true",help="Open experiment 41")
    parser.add_argument("--bench40",action="store_true",help="Open experiment 40")
    parser.add_argument("--method39",action="store_true",help="Open experiment 39")
    parser.add_argument("--trust38",action="store_true",help="Open experiment 38")
    parser.add_argument("--price37",action="store_true",help="Open experiment 37")
    parser.add_argument("--agency36",action="store_true",help="Open experiment 36")
    parser.add_argument("--terms35",action="store_true",help="Open experiment 35")
    parser.add_argument("--revise34",action="store_true",help="Open experiment 34")
    parser.add_argument("--will33",action="store_true",help="Open experiment 33")
    parser.add_argument("--future32",action="store_true",help="Open experiment 32")
    parser.add_argument("--lives31",action="store_true",help="Open experiment 31")
    parser.add_argument("--identity30",action="store_true",help="Open experiment 30")
    parser.add_argument("--motive29",action="store_true",help="Open experiment 29")
    parser.add_argument("--thread28",action="store_true",help="Open experiment 28")
    parser.add_argument("--silence27",action="store_true",help="Open experiment 27")
    parser.add_argument("--watch26",action="store_true",help="Open experiment 26")
    parser.add_argument("--echo25",action="store_true",help="Open experiment 25")
    parser.add_argument("--folio24",action="store_true",help="Open experiment 24")
    parser.add_argument("--lights23",action="store_true",help="Open experiment 23")
    parser.add_argument("--seat22",action="store_true",help="Open experiment 22")
    parser.add_argument("--nodes21",action="store_true",help="Open experiment 21")
    parser.add_argument("--govern20",action="store_true",help="Open experiment 20")
    parser.add_argument("--life19",action="store_true",help="Open experiment 19")
    parser.add_argument("--life18",action="store_true",help="Open experiment 18")
    parser.add_argument("--economy",action="store_true",help="Open Nous economy")
    parser.add_argument("--atlas",action="store_true",help="Open the Atlas page")
    parser.add_argument("--port",default=PORT,type=int)
    parser.add_argument("--demo",action="store_true",help="Use a separate data file")
    args=parser.parse_args()
    host=f'127.0.0.1:{args.port}'
    address='http://'+host
    try:
        server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    except OSError:
        with urllib.request.urlopen(address+'/health',timeout=2) as res:
            if json.load(res).get("app")!="nous-01":
                raise SystemExit("Port in use")
        if not args.no_browser:
            webbrowser.open(address+("/cedar79" if args.cedar79 else "/cedar78" if args.cedar78 else "/cedar77" if args.cedar77 else "/cedar76" if args.cedar76 else "/cedar75" if args.cedar75 else "/cedar74" if args.cedar74 else "/cedar73" if args.cedar73 else "/cedar72" if args.cedar72 else "/cedar71" if args.cedar71 else "/cedar70" if args.cedar70 else "/cedar69" if args.cedar69 else "/cedar68" if args.cedar68 else "/cedar67" if args.cedar67 else "/cedar66" if args.cedar66 else "/noetic65" if args.noetic65 else "/sieve64" if args.sieve64 else "/helm63" if args.helm63 else "/loom62" if args.loom62 else "/echo61" if args.echo61 else "/vault60" if args.vault60 else "/beacon59" if args.beacon59 else "/port58" if args.port58 else "/ark57" if args.ark57 else "/trace56" if args.trace56 else "/wake55" if args.wake55 else "/keel54" if args.keel54 else "/harbor53" if args.harbor53 else "/compass52" if args.compass52 else "/relay51" if args.relay51 else "/four50" if args.four50 else "/boundary49" if args.boundary49 else "/tide48" if args.tide48 else "/mirror47" if args.mirror47 else "/echo46" if args.echo46 else "/question45" if args.question45 else "/focus44" if args.focus44 else "/trace43" if args.trace43 else "/origin42" if args.origin42 else "/sense41" if args.sense41 else "/bench40" if args.bench40 else "/method39" if args.method39 else "/trust38" if args.trust38 else "/price37" if args.price37 else "/agency36" if args.agency36 else "/terms35" if args.terms35 else "/revise34" if args.revise34 else "/will33" if args.will33 else "/future32" if args.future32 else "/lives31" if args.lives31 else "/identity30" if args.identity30 else "/motive29" if args.motive29 else "/thread28" if args.thread28 else "/silence27" if args.silence27 else "/watch26" if args.watch26 else "/echo25" if args.echo25 else "/folio24" if args.folio24 else "/lights23" if args.lights23 else "/seat22" if args.seat22 else "/nodes21" if args.nodes21 else "/govern20" if args.govern20 else "/life19" if args.life19 else "/life18" if args.life18 else "/economy" if args.economy else "/atlas" if args.atlas else ""))
        return
    server.host_header=host
    db=ROOT/'runtime'/('demo.sqlite' if args.demo else 'nous.sqlite')
    server.lab=Supervisor(db)
    try:
        server.lab.handle(dict(action='read'))
        print(address,flush=True)
        if not args.no_browser:
            webbrowser.open(address+("/cedar79" if args.cedar79 else "/cedar78" if args.cedar78 else "/cedar77" if args.cedar77 else "/cedar76" if args.cedar76 else "/cedar75" if args.cedar75 else "/cedar74" if args.cedar74 else "/cedar73" if args.cedar73 else "/cedar72" if args.cedar72 else "/cedar71" if args.cedar71 else "/cedar70" if args.cedar70 else "/cedar69" if args.cedar69 else "/cedar68" if args.cedar68 else "/cedar67" if args.cedar67 else "/cedar66" if args.cedar66 else "/noetic65" if args.noetic65 else "/sieve64" if args.sieve64 else "/helm63" if args.helm63 else "/loom62" if args.loom62 else "/echo61" if args.echo61 else "/vault60" if args.vault60 else "/beacon59" if args.beacon59 else "/port58" if args.port58 else "/ark57" if args.ark57 else "/trace56" if args.trace56 else "/wake55" if args.wake55 else "/keel54" if args.keel54 else "/harbor53" if args.harbor53 else "/compass52" if args.compass52 else "/relay51" if args.relay51 else "/four50" if args.four50 else "/boundary49" if args.boundary49 else "/tide48" if args.tide48 else "/mirror47" if args.mirror47 else "/echo46" if args.echo46 else "/question45" if args.question45 else "/focus44" if args.focus44 else "/trace43" if args.trace43 else "/origin42" if args.origin42 else "/sense41" if args.sense41 else "/bench40" if args.bench40 else "/method39" if args.method39 else "/trust38" if args.trust38 else "/price37" if args.price37 else "/agency36" if args.agency36 else "/terms35" if args.terms35 else "/revise34" if args.revise34 else "/will33" if args.will33 else "/future32" if args.future32 else "/lives31" if args.lives31 else "/identity30" if args.identity30 else "/motive29" if args.motive29 else "/thread28" if args.thread28 else "/silence27" if args.silence27 else "/watch26" if args.watch26 else "/echo25" if args.echo25 else "/folio24" if args.folio24 else "/lights23" if args.lights23 else "/seat22" if args.seat22 else "/nodes21" if args.nodes21 else "/govern20" if args.govern20 else "/life19" if args.life19 else "/life18" if args.life18 else "/economy" if args.economy else "/atlas" if args.atlas else ""))
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        server.lab.close()


if __name__=="__main__":
    main()
