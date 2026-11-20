% Regenerate 19 plotted points of Figure 7b of Marinou, Kourouma & Mombaur, "Development and
% Validation of a Modular Sensor-Based System for Gait Analysis and Control in Lower-Limb
% Exoskeletons", Sensors 2025, 25(8), 2379, https://doi.org/10.3390/s25082379, from MATLAB's
% default random stream.  Runs in MATLAB and in GNU Octave.
%
% z = randn(779, 1) after rng('default') (= rng(0)); z(761:779) is stream positions 760-778.
% difference_s = mu + sigma * z(761:779), where mu and sigma are the mean and SD (n-1) of the 71 other
% plotted differences; y (PDF points) = A + B * difference_s with the figure's own y axis.
% The published values are marker positions stored in the PDF, so they are compared to within TOL
% PDF points (PDF coordinate precision), not to printed digits.  Same recipe as replay.py.
%
% MATLAB: randn is MATLAB's own.  Octave's randn is a different algorithm, so there the Mersenne
% Twister state of rng('default') (mt19937_seed5489_state.txt) is loaded into zig_randn_from_state.m,
% which rebuilds MATLAB's ziggurat transform.

TOL = 1e-3;  OFFSET = 760;  FIRST_P3 = 11;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(OFFSET + 19, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(OFFSET + 19, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));
z = z(OFFSET + 1:OFFSET + 19);

% published values: participant, y (PDF pt)
fid = fopen('Sensors-2025-PMC12030982-10.3390--s25082379-heel-strike-differences.csv'); fgetl(fid);
part = []; y = [];
while true
  ln = fgetl(fid);
  if ~ischar(ln), break; end
  p = strsplit(ln, ',', 'CollapseDelimiters', false);
  part(end + 1) = str2double(p{2}); y(end + 1) = str2double(p{5});
end
fclose(fid);
assert(numel(y) == 90);

% y axis: five tick marks, y_pt = A + B * seconds
fid = fopen('figure7b_axis.csv'); fgetl(fid);
tv = []; tp = [];
while true
  ln = fgetl(fid);
  if ~ischar(ln), break; end
  p = strsplit(ln, ',', 'CollapseDelimiters', false);
  if strcmp(p{1}, 'y tick')
    tv(end + 1) = str2double(p{2}); tp(end + 1) = str2double(p{3});
  end
end
fclose(fid);
c = polyfit(tv, tp, 1);  B = c(1);  A = c(2);

idx3 = find(part == 3);                      % Participant 3's 30 points in drawing order
claimed = idx3(FIRST_P3 + 1:end);            % T3 strike 2 ... T6 strike 5
others = setdiff(1:90, claimed);             % the 71 other points
d71 = (y(others) - A) / B;
mu = mean(d71);  sigma = std(d71);           % std uses n-1
gen = A + B * (mu + sigma * z);
pub = y(claimed)';
worst = max(abs(pub - gen));
n_ok = sum(abs(pub - gen) <= TOL);
printf('Participant 3, T3 strike 2 to T6 strike 5: %d of 19 marker y-coordinates within %g pt (largest difference %.2e pt); mean %.7f s, SD %.7f s of the 71 other differences\n', n_ok, TOL, worst, mu, sigma);
printf('%d of 19 plotted marker coordinates reproduced within %g pt (PDF coordinate precision)\n', n_ok, TOL);
if n_ok < 19, exit(1); end
