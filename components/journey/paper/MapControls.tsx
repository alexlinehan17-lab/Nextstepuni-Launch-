import KobraScope from "../../approved-ui-runtime";
import { Button, IconButton } from "../../ui/Button";
import { SearchField } from "../../ui/Field";
import { SelectionMark } from "../../ui/Choice";
import { PressBox } from "../../ui/List";
import React, { useEffect, useId, useLayoutEffect, useRef, useState } from "react";
import {
  LocateFixed,
  Minus,
  Move,
  Plus,
  Undo2,
  X,
} from "lucide-react";
import {
  frontier,
  visibleDiscoveries,
  buildable,
  groupFor,
  shelfGroups,
  type IslandState,
  type ShelfGroup,
} from "./model";
import { PaperGround, Scenery, TilePortrait } from "./TileArt";
import { tileById, type TileKind } from "./catalogue";
import { PaintedWorld } from "./PaintedWorld";
import { centre, points } from "./geometry";
import { piece } from "./studioModel";
import { PAPER_LANDMARKS } from "../../../functions/src/paperIslandModel";
import { OpenCorners } from "./OpenCorners";
import { coastalMap, legendById, stickerSrc, type LegendId } from "./collection";
import { StickerRaster } from "./StickerArt";
import { crewArt, crewById, type CrewId } from "../visitors/catalogue";
import { WonderRaster, WonderTileArt } from "../visitors/VisitorArt";
import { COLORS } from '../../../design/tokens';
export const defaultCamera = { x: 0, y: -75, zoom: 1 };
export type Camera = typeof defaultCamera;
/** The pan layer is this many times the visible map in each direction (paper.css
 * `.island-pan`, inset -25%), so a drag uncovers painted sea, not bare container. */
const OVERSCAN = 1.5;
const bound = (camera: Camera): Camera => ({
  x: Number.isFinite(camera.x) ? camera.x : 0,
  y: Number.isFinite(camera.y) ? camera.y : 0,
  zoom: Math.max(0.8, Math.min(1.8, camera.zoom)),
});
export function IslandMap({
  world,
  building,
  chosen,
  chosenWonder,
  candidate,
  onCandidate,
  onInspect,
  onDiscover,
  onTreasure,
  onInspectWonder,
  visitor,
  onVisit,
  camera,
  setCamera,
  editable,
  selectedTile,
  onSelectTile,
  label = "Your island. Drag to explore, use arrow keys to pan, or select an open corner in build mode.",
}: {
  world: IslandState;
  building: boolean;
  chosen: TileKind;
  chosenWonder?: CrewId | null;
  candidate: string | null;
  onCandidate: (key: string) => void;
  onInspect: (kind: TileKind) => void;
  onDiscover: (id: LegendId) => void;
  onTreasure: (id: string) => void;
  onInspectWonder?: (id: CrewId) => void;
  visitor?: { id:CrewId; q:number; r:number };
  onVisit?: (id:CrewId) => void;
  camera: Camera;
  setCamera: React.Dispatch<React.SetStateAction<Camera>>;
  /** Build mode: placed tiles that can be swapped or removed, by cell key → name. */
  editable?: Map<string, string>;
  selectedTile?: string | null;
  onSelectTile?: (key: string) => void;
  /** The map's accessible name; a classmate's island names its owner. */
  label?: string;
}) {
  const silhouetteId = `journey-silhouette-${useId().replace(/:/g, "")}`;
  const [narrow, setNarrow] = useState(
    () => window.matchMedia("(max-width:700px)").matches,
  );
  useEffect(() => {
    const media = window.matchMedia("(max-width:700px)"),
      change = () => setNarrow(media.matches);
    media.addEventListener("change", change);
    return () => media.removeEventListener("change", change);
  }, []);
  const renderZoom = camera.zoom * (narrow ? (building ? 1.2 : 0.8) : 1),
    renderY = camera.y;
  // A drag moves the whole map as one composited layer and commits the camera
  // once, on release. Committing it per pointermove re-rendered every tile and
  // rebuilt the painted world (four full-size canvases) on every finger
  // movement — the island lag students reported on school iPads (2026-10-12).
  const panRef = useRef<HTMLDivElement>(null),
    frame = useRef(0),
    drag = useRef<{
      x: number;
      y: number;
      px: number;
      py: number;
      scale: number;
      dx: number;
      dy: number;
      /** Furthest the layer may shift before its overscan edge shows (px). */
      reachX: number;
      reachY: number;
    } | null>(null),
    movingWonder=chosenWonder?world.placed.find(cell=>cell.wonderId===chosenWonder):undefined,
    slots = frontier(chosenWonder?world.placed.filter(cell=>cell.wonderId!==chosenWonder):world.placed)
      .filter(slot=>slot.key!==movingWonder?.key),
    preview = building ? slots.find((c) => c.key === candidate) : undefined,
    seen = visibleDiscoveries(world.placed),
    ghost = preview ? piece(preview.q, preview.r, chosen,undefined,chosenWonder??undefined) : null;
  const selectedName=chosenWonder?crewById[chosenWonder].wonder:tileById[chosen].name;
  // The overscanned layer scales its CSS box and its viewBox by the same
  // factor, so world units per pixel and the centre are unchanged.
  const view = {
    x: camera.x - (920 * OVERSCAN) / renderZoom,
    y: renderY - (620 * OVERSCAN) / renderZoom,
    width: (1840 * OVERSCAN) / renderZoom,
    height: (1240 * OVERSCAN) / renderZoom,
  };
  // The new camera and the cleared offset reach the screen in the same frame:
  // layout effects run before paint, and PaintedWorld repaints in its own.
  useLayoutEffect(() => {
    if (panRef.current) panRef.current.style.transform = "";
  }, [camera.x, camera.y, renderZoom]);
  useEffect(() => () => cancelAnimationFrame(frame.current), []);
  const endDrag = () => {
    const p = drag.current;
    drag.current = null;
    cancelAnimationFrame(frame.current);
    frame.current = 0;
    if (!p || (!p.dx && !p.dy)) {
      if (panRef.current) panRef.current.style.transform = "";
      return;
    }
    setCamera((c) =>
      bound({ ...c, x: p.px - p.dx * p.scale, y: p.py - p.dy * p.scale }),
    );
  };
  return (
    <div className="island-map-container">
      <div className="island-pan" ref={panRef}>
        <PaintedWorld placed={world.placed} style="pencilatlas" view={view} />
        <svg
          className="student-map"
          style={{ "--map-silhouette": `url(#${silhouetteId})` } as React.CSSProperties}
          viewBox={`${view.x} ${view.y} ${view.width} ${view.height}`}
          preserveAspectRatio="xMidYMid slice"
          role="group"
          tabIndex={0}
          aria-label={label}
          onPointerDown={(e) => {
            if ((e.target as Element).closest("[data-map-control]")) return;
            const rect = e.currentTarget.getBoundingClientRect();
            drag.current = {
              x: e.clientX,
              y: e.clientY,
              px: camera.x,
              py: camera.y,
              scale: Math.min(view.width / rect.width, view.height / rect.height),
              dx: 0,
              dy: 0,
              reachX: (rect.width * (OVERSCAN - 1)) / OVERSCAN / 2 * 0.8,
              reachY: (rect.height * (OVERSCAN - 1)) / OVERSCAN / 2 * 0.8,
            };
            e.currentTarget.setPointerCapture(e.pointerId);
          }}
          onPointerMove={(e) => {
            const p = drag.current;
            if (!p) return;
            // Whole pixels: a fractional offset can make WebKit re-rasterise the layer.
            p.dx = Math.round(e.clientX - p.x);
            p.dy = Math.round(e.clientY - p.y);
            if (!frame.current)
              frame.current = requestAnimationFrame(() => {
                frame.current = 0;
                const q = drag.current;
                if (!q || !panRef.current) return;
                if (Math.abs(q.dx) > q.reachX || Math.abs(q.dy) > q.reachY) {
                  // A long drag would uncover the edge of the overscan: commit
                  // the camera here and carry on from the new origin.
                  const x = q.px - q.dx * q.scale,
                    y = q.py - q.dy * q.scale;
                  Object.assign(q, { x: q.x + q.dx, y: q.y + q.dy, px: x, py: y, dx: 0, dy: 0 });
                  setCamera((c) => bound({ ...c, x, y }));
                  return;
                }
                panRef.current.style.transform = `translate3d(${q.dx}px, ${q.dy}px, 0)`;
              });
          }}
          onPointerUp={endDrag}
          onPointerCancel={endDrag}
          onKeyDown={(e) => {
            if (e.target !== e.currentTarget) return;
            const moves: Record<string, [number, number]> = {
              ArrowLeft: [-75, 0],
              ArrowRight: [75, 0],
              ArrowUp: [0, -75],
              ArrowDown: [0, 75],
            };
            if (moves[e.key]) {
              e.preventDefault();
              const [x, y] = moves[e.key];
              setCamera((c) => bound({ ...c, x: c.x + x, y: c.y + y }));
            }
            if (e.key === "Home") {
              e.preventDefault();
              setCamera(defaultCamera);
            }
          }}
        >
          <defs>
            <filter id={silhouetteId} x="-15%" y="-15%" width="130%" height="130%" colorInterpolationFilters="sRGB">
              <feMorphology in="SourceAlpha" operator="dilate" radius="3" result="edge" />
              <feFlood floodColor="#111111" result="ink" />
              <feComposite in="ink" in2="edge" operator="in" result="silhouette" />
              <feMerge><feMergeNode in="silhouette" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
          </defs>
          {building &&
            slots.map((cell, index) => (
              <g
                key={cell.key}
                data-map-control="slot"
                data-open-corner={cell.key}
                role="button"
                tabIndex={0}
                aria-label={`Preview ${selectedName} at open corner ${index + 1}`}
                aria-pressed={candidate === cell.key}
                transform={`translate(${cell.x} ${cell.y})`}
                className={`map-placement-slot ${candidate === cell.key ? "selected" : ""}`}
                onClick={() => onCandidate(cell.key)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    onCandidate(cell.key);
                  }
                }}
              >
                <polygon points={points()} fill="transparent" />
                <OpenCorners />
                <polygon
                  className="slot-highlight"
                  points={points()}
                  pointerEvents="none"
                />
              </g>
            ))}
          <g pointerEvents="none">
            <PaperGround cells={world.placed} />
            {ghost && <PaperGround cells={[ghost]} opacity={0.66} />}
            {/* The selected tile's wash sits on the ground, under the scenery,
                so it never tints a neighbour's tall art; the outline stays on top. */}
            {building && selectedTile && (() => {
              const cell = world.placed.find(c => c.key === selectedTile);
              return cell ? <polygon className="island-tile-edit-wash" points={points(cell.x, cell.y)} /> : null;
            })()}
          </g>
          {[...world.placed, ...(ghost ? [ghost] : [])]
            .sort((a, b) => a.y - b.y || a.x - b.x)
            .map((cell) => (
              <g
                key={cell.key}
                data-island-tile={cell.key === ghost?.key ? undefined : cell.kind}
                data-cell={cell.key}
                data-ink-edge={cell.inkEdge.variant}
                data-wonder-tile={cell.key===ghost?.key?undefined:cell.wonderId}
                pointerEvents={building ? "none" : undefined}
                opacity={cell.key === ghost?.key ? 0.68 : 1}
              >
                {cell.wonderId?<WonderRaster id={cell.wonderId} x={cell.x} y={cell.y}/>:<Scenery kind={cell.kind} x={cell.x} y={cell.y} />}
              </g>
            ))}
          {!building &&
            world.placed.map((cell) => (
              <polygon
                key={cell.key}
                data-map-control="tile"
                className="island-tile-hit"
                points={points(cell.x, cell.y)}
                fill="transparent"
                role="button"
                tabIndex={0}
                aria-label={`Inspect ${cell.wonderId?crewById[cell.wonderId].wonder:tileById[cell.kind].name}`}
                onClick={() => {
                  const cache = PAPER_LANDMARKS.find(
                    (d) =>
                      d.q === cell.q && d.r === cell.r && d.kind === "treasure",
                  );
                  if (cache) onTreasure(cache.id);
                  else if (cell.wonderId) onInspectWonder?.(cell.wonderId);
                  else onInspect(cell.kind);
                }}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    if (cell.wonderId) onInspectWonder?.(cell.wonderId);
                    else onInspect(cell.kind);
                  }
                }}
              />
            ))}
          {building && editable && world.placed.filter(cell => editable.has(cell.key)).map(cell => {
            const selected = selectedTile === cell.key, name = editable.get(cell.key)!;
            return (
              <polygon
                key={`edit-${cell.key}`}
                data-map-control="tile-edit"
                data-edit-tile={cell.key}
                className={`island-tile-edit ${selected ? "selected" : ""}`}
                points={points(cell.x, cell.y)}
                role="button"
                tabIndex={0}
                aria-label={`Swap or remove ${name}`}
                aria-pressed={selected}
                onClick={() => onSelectTile?.(cell.key)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    onSelectTile?.(cell.key);
                  }
                }}
              />
            );
          })}
          {ghost && (
            <polygon
              points={points(ghost.x, ghost.y)}
              fill="none"
              stroke={COLORS.accent}
              strokeWidth="3"
              pointerEvents="none"
              data-placement-preview={ghost.key}
            />
          )}
          {seen.map((d) => {
            const pos = centre(d.q, d.r);
            return (
              <g
                key={d.id}
                transform={`translate(${pos.x} ${pos.y})`}
                data-map-control="discovery"
                data-visible-discovery={d.id}
                className="student-discovery"
                role="button"
                tabIndex={0}
                aria-label={`Discover ${legendById[d.id].name}`}
                onClick={() => onDiscover(d.id)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    onDiscover(d.id);
                  }
                }}
              >
                <g className="map-character-art"><StickerRaster
                  src={stickerSrc(d.id)}
                  x={-80}
                  y={-80}
                  size={160}
                /></g>
              </g>
            );
          })}
          {!building&&visitor&&onVisit&&<g
            className="map-visitor" data-map-control="visitor" data-visitor={visitor.id}
            transform={`translate(${centre(visitor.q,visitor.r).x+70} ${centre(visitor.q,visitor.r).y-190})`}
            role="button" tabIndex={0} aria-label={`Meet ${crewById[visitor.id].name}`}
            onClick={()=>onVisit(visitor.id)} onKeyDown={event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();onVisit(visitor.id);}}}
          ><image className="map-character-art" href={crewArt(visitor.id)} x="-52" y="-100" width="104" height="104"/><rect x="-54" y="7" width="108" height="29" rx="5"/><text y="27">{crewById[visitor.id].name}</text></g>}
        </svg>
      </div>
      <div className="map-navigation">
        <span>
          <Move size={13} /> Drag to explore
        </span>
        <div>
          <button
            aria-label="Zoom out"
            disabled={camera.zoom <= 0.8}
            onClick={() =>
              setCamera((c) => bound({ ...c, zoom: c.zoom - 0.15 }))
            }
          >
            <Minus size={17} />
          </button>
          <small>{Math.round(camera.zoom * 100)}%</small>
          <button
            aria-label="Zoom in"
            disabled={camera.zoom >= 1.8}
            onClick={() =>
              setCamera((c) => bound({ ...c, zoom: c.zoom + 0.15 }))
            }
          >
            <Plus size={17} />
          </button>
          <button
            aria-label="Centre island"
            onClick={() => setCamera(defaultCamera)}
          >
            <LocateFixed size={18} />
          </button>
        </div>
      </div>
    </div>
  );
}

/** A tile's picture: the tile standing in a band of the island's own sea, the way a found sticker stands on its
 *  piece of map. Used by the tile card and by Build's bar. The sea stays its light paper drawing in dark (a
 *  picture in a dark frame, 29 Nov 2026). Hidden from a screen reader: the name beside it says what it is. */
export function TileCardPicture({ children, className = "", ref }: {
  children?: React.ReactNode;
  className?: string;
  ref?: React.Ref<HTMLSpanElement>;
}) {
  return (
    <span ref={ref} className={`tile-card-picture ${className}`.trim()} aria-hidden="true"
      style={{ "--island-sea": `url(${coastalMap})` } as React.CSSProperties}>
      {children}
    </span>
  );
}

/** The tile's drawing is made only once its card comes near the screen: 55 cards of drawn tiles in one grid would
 *  otherwise bring back the island lag students reported on school iPads (12 Oct 2026). The first rows draw at
 *  once, the rest as they scroll in; the sea behind each is one shared picture. */
function ShelfPortrait({ kind }: { kind: TileKind }) {
  const ref = useRef<HTMLSpanElement>(null),
    [visible, setVisible] = useState(false);
  useEffect(() => {
    const node = ref.current;
    if (!node) return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          setVisible(true);
          observer.disconnect();
        }
      },
      { rootMargin: "150px" },
    );
    observer.observe(node);
    return () => observer.disconnect();
  }, []);
  return (
    <TileCardPicture ref={ref}>
      {visible ? <TilePortrait kind={kind} /> : null}
    </TileCardPicture>
  );
}

export interface TileCardProps {
  /** The tile's picture, a TileCardPicture (or the lazy ShelfPortrait). */
  picture: React.ReactNode;
  name: string;
  /** "120 JP", "12 earned tiles", "Earned · yours to place". */
  price: string;
  /** A price in Journey Points is counted: the readout type. Words are not. */
  counted?: boolean;
  /** What the tile means for this student, in words, so nothing rests on colour: "Save 35 more JP" (ink),
   *  "On your island" (quiet). */
  status?: string;
  statusQuiet?: boolean;
  chosen: boolean;
  onChoose: () => void;
}

/** The tile card, made once (Alex, 3 Dec 2026, Build "Shop, then island"): a box you press. The tile stands in its
 *  piece of the island's sea, its name in full (never cut), its price in the readout type and one line of what it
 *  means for you. Chosen is the ink outline with the tick that draws. */
export function TileCard({ picture, name, price, counted = false, status, statusQuiet = false, chosen, onChoose }: TileCardProps) {
  const wordsId = useId();
  return (
    <PressBox className="tile-card" label={`Choose ${name}`} pressed={chosen} describedBy={wordsId} onPress={onChoose}>
      <SelectionMark on={chosen} />
      {picture}
      <strong className="tile-card-name t-row">{name}</strong>
      <span className="tile-card-words" id={wordsId}>
        <span className={`tile-card-price${counted ? " ui-readout" : ""}`}>{price}</span>
        {/* The line is kept when it is empty, so every card in the grid is one height. */}
        {status ? " " : null}<span className={`tile-card-status${statusQuiet ? " is-quiet" : ""}`}>{status}</span>
      </span>
    </PressBox>
  );
}

/** Build, step one: every tile on a page of its own under the island's bar (as the Fieldbook and Your year open).
 *  The headline and the island welcome's own line, the search, the kinds with how many of each (the counts on a
 *  laptop), and a grid of tile cards. Choosing a tile takes the student to the island to place it. */
export function TileShelf({
  title,
  line,
  chosen,
  chosenWonder,
  wonders=[],
  placedWonders=[],
  owned,
  onChooseWonder,
  onChoose,
  balance,
  credits = 0,
  group,
  setGroup,
}: {
  title: React.ReactNode;
  line: React.ReactNode;
  chosen: TileKind;
  chosenWonder?: CrewId | null;
  wonders?: CrewId[];
  /** The visitors' gifts already standing on the island. */
  placedWonders?: CrewId[];
  /** The kinds of tile already on the island: "On your island". */
  owned?: ReadonlySet<string>;
  onChooseWonder?: (id:CrewId)=>void;
  onChoose: (kind: TileKind) => void;
  balance: number;
  credits?: number;
  group: ShelfGroup;
  setGroup: (group: ShelfGroup) => void;
}) {
  const [query, setQuery] = useState("");
  const scroller = useRef<HTMLDivElement>(null);
  const search = query.trim().toLowerCase();
  const items = buildable.filter(
    tile => (group === "All tiles" || groupFor(tile.id) === group)
      && tile.name.toLowerCase().includes(search),
  );
  const visibleWonders = wonders.filter(id => crewById[id].wonder.toLowerCase().includes(search));
  const groups = wonders.length ? [...shelfGroups, "Wonder tiles" as const] : shelfGroups;
  const tileCount = group === "Wonder tiles" ? visibleWonders.length : items.length;
  const kindCount = (name: ShelfGroup) =>
    name === "Wonder tiles" ? wonders.length : name === "All tiles" ? buildable.length : buildable.filter(tile => groupFor(tile.id) === name).length;
  // A new kind or search starts the grid at its top. Change tile returns to the page as it was left: it stays
  // drawn while the student is on the island, so the kind, the search and the scroll place are all kept.
  useEffect(() => {
    scroller.current?.scrollTo({ left: 0, top: 0, behavior: "instant" });
  }, [group, query]);
  return (
    <div className="tile-shop">
      <div className="tile-shop-head">
        <h2 className="t-title">{title}</h2>
        <p className="t-sub">{line}</p>
      </div>
      <div className="tile-shop-find">
        <SearchField label="Search tiles" placeholder="Find a tile…"
          value={query} onChange={event => setQuery(event.target.value)} />
        <span className="tile-shop-count t-meta">{tileCount} {tileCount === 1 ? "tile" : "tiles"}</span>
      </div>
      <nav className="tile-shop-kinds" aria-label="Tile categories">
        {groups.map((name) => (
          <button
            key={name}
            type="button"
            aria-pressed={group === name}
            onClick={() => setGroup(name)}
          >
            {name}{" "}
            <span className="tile-shop-kind-count ui-readout">{kindCount(name)}</span>
          </button>
        ))}
      </nav>
      <div className="tile-shop-grid" ref={scroller}>
        {items.map((item) => {
          const earned = item.id === "meadow" && credits > 0;
          const price = earned ? 0 : item.price;
          const short = price > balance ? price - balance : 0;
          return (
            <TileCard
              key={item.id}
              picture={<ShelfPortrait kind={item.id} />}
              name={item.name}
              price={earned ? `${credits} earned tiles` : `${price} JP`}
              counted={!earned}
              status={short ? `Save ${short} more JP` : owned?.has(item.id) ? "On your island" : undefined}
              statusQuiet={!short}
              chosen={!chosenWonder && chosen === item.id}
              onChoose={() => onChoose(item.id)}
            />
          );
        })}
        {group === "Wonder tiles" && visibleWonders.map(id => (
          <TileCard
            key={id}
            picture={<TileCardPicture><WonderTileArt id={id} className="tile-portrait" /></TileCardPicture>}
            name={crewById[id].wonder}
            price="Earned · yours to place"
            status={placedWonders.includes(id) ? "On your island" : undefined}
            statusQuiet
            chosen={chosenWonder === id}
            onChoose={() => onChooseWonder?.(id)}
          />
        ))}
        {tileCount === 0 && <p className="tile-shop-empty">No tiles match. Try another name or category.</p>}
      </div>
    </div>
  );
}

/** Build, step two: the whole island with one slim bar at its foot. What the student is holding (its picture, its
 *  name in full, its price), what it means for them in words, Change tile (back to the tiles, as they were left),
 *  Undo and Place. On a laptop one row; on a phone a short sheet resting above the tab bar. */
export function Placement({
  world,
  chosen,
  chosenWonder,
  candidate,
  onPlace,
  onUndo,
  onChangeTile,
  busy = false,
  phone = false,
  nameRef,
}: {
  world: IslandState;
  chosen: TileKind;
  chosenWonder?: CrewId | null;
  candidate: string | null;
  onPlace: () => void;
  onUndo: () => void;
  onChangeTile: () => void;
  busy?: boolean;
  phone?: boolean;
  /** The tile's name: where focus lands when the student comes from the tiles. */
  nameRef?: React.Ref<HTMLHeadingElement>;
}) {
  const item = chosenWonder?{...tileById.meadow,name:crewById[chosenWonder].wonder,description:crewById[chosenWonder].wonderStory,price:0}:tileById[chosen],
    t = {
      ...item,
      price: chosenWonder||chosen === "meadow" && world.credits > 0 ? 0 : item.price,
    },
    canPay = world.balance >= t.price;
  const placeLabel = chosenWonder ? (world.placed.some(tile => tile.wonderId === chosenWonder) ? "Move this Wonder" : "Place this Wonder") : "Place this tile";
  return (
    <aside className="build-bar" aria-label="Your selected tile">
      <span className="sr-only">{candidate ? "Ready to place" : "Choose a corner"}</span>
      <TileCardPicture className="build-bar-picture">
        {chosenWonder ? <WonderTileArt id={chosenWonder} className="tile-portrait" /> : <TilePortrait kind={chosen} />}
      </TileCardPicture>
      <h3 className="build-bar-name" ref={nameRef} tabIndex={-1}>{t.name}</h3>
      <span className={`build-bar-price${chosenWonder ? "" : " ui-readout"}`}>{chosenWonder?"A visitor’s gift":`${t.price} JP`}</span>
      <Button size={phone ? "sm" : "md"} className="build-bar-change" onClick={onChangeTile}>Change tile</Button>
      <Button size={phone ? "lg" : "md"} className="build-bar-undo" aria-label="Undo last change"
        aria-disabled={busy || !world.history.length || undefined}
        onClick={() => { if (!busy && world.history.length) onUndo(); }}>
        <Undo2 size={16} strokeWidth={2} aria-hidden="true" /> Undo
      </Button>
      <Button
        kind="main"
        size={phone ? "lg" : "md"}
        block
        arrow="forward"
        className="build-bar-place"
        aria-busy={busy || undefined}
        unavailable={!canPay ? `Save ${t.price - world.balance} more JP to place it.` : undefined}
        missing={canPay && !candidate ? { sentence: "Select a spot on your island", goTo: () => {} } : undefined}
        onClick={() => { if (!busy) onPlace(); }}
      >
        {busy ? "Saving…" : placeLabel}
      </Button>
      <p className="build-bar-foot">
        {candidate && canPay
          ? chosenWonder?"Your gift · no Journey Points needed":`${world.balance - t.price} JP left after placing`
          : "Tap a tile on your island to swap or remove it"}
      </p>
    </aside>
  );
}

/** Build, a placed tile selected: the same bar, holding that tile. Swap it for the tile in hand, or take it off;
 *  Change tile chooses which tile to swap in. On a phone the bar takes more rows: the note, Swap, then Undo and
 *  Remove. */
export function TileEditor({
  name,
  kind,
  wonderId,
  replaceName,
  replaceNote,
  replaceBlock,
  removeNote,
  removeBlock,
  note,
  busy,
  onReplace,
  onUndo,
  canUndo,
  onRemove,
  onClose,
  onChangeTile,
  phone = false,
  nameRef,
}: {
  name: string;
  /** The placed tile's own kind, for its picture (a visitor's gift: `wonderId`). */
  kind: TileKind;
  wonderId?: CrewId;
  replaceName: string;
  replaceNote: string;
  replaceBlock: string | null;
  removeNote: string;
  removeBlock: string | null;
  /** Why a button is unavailable, when one is. */
  note: string | null;
  busy: boolean;
  onReplace: () => void;
  onUndo: () => void;
  canUndo: boolean;
  onRemove: () => void;
  onClose: () => void;
  onChangeTile: () => void;
  phone?: boolean;
  nameRef?: React.Ref<HTMLHeadingElement>;
}) {
  return (
    <aside className="build-bar build-bar--edit" aria-label={`Change ${name}`}>
      <span className="sr-only">Edit selected tile</span>
      <TileCardPicture className="build-bar-picture">
        {wonderId ? <WonderTileArt id={wonderId} className="tile-portrait" /> : <TilePortrait kind={kind} />}
      </TileCardPicture>
      <div className="build-bar-held">
        <div className="build-bar-title">
          <h3 className="build-bar-name" ref={nameRef} tabIndex={-1}>{name}</h3>
          <IconButton className="build-bar-close" label="Stop changing this tile" onClick={onClose}
            icon={<X className="ui-icon" width={20} height={20} strokeWidth={1.75} aria-hidden="true" />} />
        </div>
        <p className="build-bar-note" role={note ? "status" : undefined}>
          {note || "Choose a shelf tile to swap in, or tap an open corner to build."}
        </p>
      </div>
      <div className="build-bar-actions">
        <Button size={phone ? "sm" : "md"} className="build-bar-change" onClick={onChangeTile}>Change tile</Button>
        <Button size={phone ? "lg" : "md"} className="build-bar-undo" aria-label="Undo last change"
          aria-disabled={busy || !canUndo || undefined}
          onClick={() => { if (!busy && canUndo) onUndo(); }}>
          <Undo2 size={16} strokeWidth={2} aria-hidden="true" /> Undo
        </Button>
        <Button
          size={phone ? "lg" : "md"}
          className="build-bar-remove"
          aria-disabled={busy || !!removeBlock || undefined}
          onClick={() => { if (!busy && !removeBlock) onRemove(); }}
        >
          Remove tile<small> · {removeNote}</small>
        </Button>
        <Button
          kind="main"
          size={phone ? "lg" : "md"}
          block={phone}
          className="build-bar-swap"
          aria-busy={busy || undefined}
          aria-disabled={busy || !!replaceBlock || undefined}
          onClick={() => { if (!busy && !replaceBlock) onReplace(); }}
        >
          {busy ? "Saving…" : `Swap for ${replaceName}`}{replaceNote ? <small> · {replaceNote}</small> : null}
        </Button>
      </div>
    </aside>
  );
}

export function Overlay({
  children,
  title,
  onClose,
  className="",
  scrollKey,
}: {
  children: React.ReactNode;
  title: string;
  onClose: () => void;
  className?: string;
  scrollKey?: string;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    ref.current?.showModal();
  }, []);
  useLayoutEffect(() => {
    if (ref.current) ref.current.scrollTop=0;
  }, [title,scrollKey]);
  return (
    <dialog
      className={`journey-paper island-dialog frame-dialog-native ${className}`}
      ref={ref}
      aria-label={title}
      onCancel={onClose}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <button
        className="dialog-close"
        aria-label="Close panel"
        onClick={onClose}
      >
        <X size={22} />
      </button>
      <KobraScope className="journey-panel-controls">{children}</KobraScope>
    </dialog>
  );
}
