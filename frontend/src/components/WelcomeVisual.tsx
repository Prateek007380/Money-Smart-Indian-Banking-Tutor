import React from "react";

export function WelcomeVisual() {
  return (
    <svg className="welcome-visual" viewBox="0 0 220 260" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
      <defs>
        <pattern id="welcome-dots" width="13" height="13" patternUnits="userSpaceOnUse">
          <circle cx="2" cy="2" r="1" fill="#9ab596" />
        </pattern>
        <linearGradient id="welcome-coin" x2=".8" y2="1">
          <stop stopColor="#f3d48c" /><stop offset="1" stopColor="#cc9b49" />
        </linearGradient>
      </defs>
      <rect width="220" height="260" fill="url(#welcome-dots)" opacity=".65" />
      <g fill="none" stroke="#a7bfa0" strokeWidth="1.2">
        <ellipse cx="119" cy="119" rx="91" ry="94" /><ellipse cx="119" cy="119" rx="78" ry="80" />
      </g>
      <g stroke="#42694c" strokeWidth="1.7" strokeLinejoin="round">
        <path d="M28 179 120 157 193 181 88 208Z" fill="#aac49d" />
        <path d="M28 179v10l60 29v-10z" fill="#6e9570" />
        <path d="m88 208 105-27v10L88 218z" fill="#86a87c" />
        <path d="m43 166 77-19 55 20-87 24z" fill="#e7efda" />
        <path d="m43 166 45 25v8l-45-24z" fill="#9ab48f" />
        <path d="m88 191 87-24v8l-87 24z" fill="#b9cfa9" />
        <path d="m51 112 53-40 66 22-64 39z" fill="#e3ecd3" />
        <path d="m51 112 55 21v9l-55-21z" fill="#81a477" />
        <path d="m106 133 64-39v10l-64 38z" fill="#a1bd90" />
        <path d="m58 121 9 4v36l-9-4zM76 128l9 3v37l-9-4zM94 135l9 3v37l-9-4z" fill="#d7e5c6" />
        <path d="m113 137 8-6v36l-8 6zM132 124l8-6v35l-8 6zM151 111l8-6v35l-8 6z" fill="#bdd3ad" />
        <ellipse cx="153" cy="66" rx="24" ry="28" fill="#af803d" />
        <ellipse cx="148" cy="63" rx="24" ry="28" fill="url(#welcome-coin)" />
        <ellipse cx="148" cy="63" rx="18" ry="22" fill="none" stroke="#9b7336" />
      </g>
      <text x="148" y="73" textAnchor="middle" fontSize="27" fontFamily="Georgia,serif" fill="#795323">₹</text>
      <path d="M26 74v14m-7-7h14M190 129v10m-5-5h10" stroke="#6a8a59" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}
