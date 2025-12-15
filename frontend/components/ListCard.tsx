type Props = { title: string; items: string[]; emptyText: string };

export default function ListCard({ title, items, emptyText }: Props) {
  return (
    <div className="rounded-2xl border p-5 bg-white">
      <h2 className="text-lg font-semibold">{title}</h2>
      {items.length === 0 ? (
        <p className="mt-2 text-sm text-gray-600">{emptyText}</p>
      ) : (
        <div className="mt-3 flex flex-wrap gap-2">
          {items.map((item) => (
            <span
              key={item}
              className="rounded-full border px-3 py-1 text-xs bg-gray-50"
            >
              {item}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
